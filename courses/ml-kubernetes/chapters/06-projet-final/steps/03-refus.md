---
title: Un refus, un retour, un runbook
points: 35
checks:
  - name: "L'histoire est dans Git : la version 3 livrée après la 4, puis retirée par un git revert"
    run: |-
      git log origin/main --reverse --format='%h %s' -G'KORI_MODELE_VERSION, value' -- k8s/api.yaml > /tmp/kori-log; n=$(while read -r h s; do git show "$h:k8s/api.yaml" | grep -oE 'KORI_MODELE_VERSION, value: "[0-9]+"' | grep -oE '[0-9]+' | head -n 1; done < /tmp/kori-log | tail -n 3 | tr '\n' ' '); echo "$n| $(tail -n 1 /tmp/kori-log | cut -d' ' -f2)"
    expect:
      equals: "4 3 4 | Revert"
  - name: "Le canari de la version 3 a encore été refusé (deux refus en tout)"
    run: |-
      python3 - <<'PY'
      import json, subprocess
      k = lambda *a: json.loads(subprocess.run(["kubectl", "--context", "kind-kori", "-n", "kori", "get", *a, "-o", "json"], capture_output=True, text=True).stdout)["items"]
      cle = "rollouts-pod-template-hash"
      version = {r["metadata"]["labels"].get(cle): next(e["value"] for e in r["spec"]["template"]["spec"]["containers"][0]["env"] if e["name"] == "KORI_MODELE_VERSION") for r in k("rs", "-l", "app=kori-api")}
      analyses = [(version.get(a["metadata"]["labels"].get(cle)), a["status"]["phase"], {m["name"]: m["phase"] for m in a["status"].get("metricResults", [])}) for a in k("analysisrun")]
      print(sum(v == "3" and m.get("taux-de-refus") == "Failed" for v, p, m in analyses))
      PY
    expect:
      gt: 1
  - name: "Tout est rentré dans l'ordre : Application synchronisée et sans échec, version 4 servie"
    run: |-
      echo "$(kubectl --context kind-kori -n argocd get application kori -o jsonpath='{.status.sync.status} {.status.health.status}' | sed 's/Progressing/Healthy/') $(curl -s http://127.0.0.1:8030/pret | python3 -c "import json, sys; print(json.load(sys.stdin)['version'])")"
    expect:
      equals: "Synced Healthy 4"
  - name: "RUNBOOK.md a ses quatre sections, et donne les vraies commandes"
    run: |-
      echo "$(grep -cE '^## (Livrer un modèle|Un canari est refusé|Revenir en arrière|MLflow est en panne)$' RUNBOOK.md) $(grep -c 'git revert' RUNBOOK.md) $(grep -c 'analysisrun' RUNBOOK.md)" | awk '{print ($1 == 4 && $2 > 0 && $3 > 0) ? "complet" : "incomplet (" $0 ")"}'
    expect:
      equals: "complet"
hints:
  - "L'API répond encore avec la version 3 : le pod du canari refusé vit une trentaine de secondes de plus. Attends, et valide de nouveau."
  - "git revert HEAD crée un commit qui annule le dernier ; son message commence par « Revert », garde-le."
  - "Attends que le canari ait échoué (Rollout Degraded) avant le git revert : sinon, l'analyse est interrompue et ne compte pas comme un refus."
  - "L'Application reste Degraded après le push : force la relecture avec l'annotation refresh."
---

Un collègue, qui n'a pas lu ton historique, livre la version 3, celle que le canari avait refusée au chapitre 4. Joue son rôle :

1. passe `k8s/api.yaml` à la version 3, commite, pousse ;
2. observe : le canari, l'analyse, puis `Degraded` sur le Rollout **et** sur l'Application ;
3. vérifie que les clients sont toujours servis par la version 4 ;
4. remets Git d'accord avec la réalité, avec un `git revert`, puis pousse.

Termine par `RUNBOOK.md`, à la racine du dépôt, pour l'équipe d'astreinte. Quatre sections, avec des commandes qu'on peut copier :

- `## Livrer un modèle` : de l'entraînement au commit, et comment suivre le canari ;
- `## Un canari est refusé` : comment le voir, comment trouver la mesure fautive (les `analysisrun`), quoi faire, et quoi **ne pas** faire ;
- `## Revenir en arrière` : quand le canari a réussi, mais que le modèle pose problème plus tard ;
- `## MLflow est en panne` : ce qui continue de marcher, ce qui est bloqué.

Commite-le et pousse-le aussi.

Quand tu as fini : `kind delete cluster --name kori && docker rm -f kori-depot` libère ta machine.
