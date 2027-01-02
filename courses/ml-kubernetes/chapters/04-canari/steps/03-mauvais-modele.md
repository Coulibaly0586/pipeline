---
title: Le modèle qui passait les tests
points: 40
checks:
  - name: "La version 3 a été entraînée avec --equilibrer, et son AUC est aussi bonne que celle de la version 2"
    run: |-
      python3 - <<'PY'
      import json, urllib.request as u
      B = "http://127.0.0.1:5030/api/2.0/mlflow/"
      def run(v):
          r = json.load(u.urlopen(B + f"model-versions/get?name=risque-credit&version={v}"))["model_version"]["run_id"]
          d = json.load(u.urlopen(B + "runs/get?run_id=" + r))["run"]["data"]
          return {p["key"]: p["value"] for p in d["params"]}, {m["key"]: m["value"] for m in d["metrics"]}["auc_evaluation"]
      p3, a3 = run(3)
      print("équilibrée" if p3["equilibrer"] == "True" else "non équilibrée", "| AUC équivalente" if abs(a3 - run(2)[1]) < 0.01 else "| AUC différente")
      PY
    expect:
      equals: "équilibrée | AUC équivalente"
  - name: "Le canari de la version 3 a été refusé sur son taux de refus"
    run: |-
      python3 - <<'PY'
      import json, subprocess
      k = lambda *a: json.loads(subprocess.run(["kubectl", "--context", "kind-kori", "-n", "kori", "get", *a, "-o", "json"], capture_output=True, text=True).stdout)["items"]
      cle = "rollouts-pod-template-hash"
      version = {r["metadata"]["labels"].get(cle): next(e["value"] for e in r["spec"]["template"]["spec"]["containers"][0]["env"] if e["name"] == "KORI_MODELE_VERSION") for r in k("rs", "-l", "app=kori-api")}
      analyses = [(version.get(a["metadata"]["labels"].get(cle)), a["status"]["phase"], {m["name"]: m["phase"] for m in a["status"].get("metricResults", [])}) for a in k("analysisrun")]
      print("refusé" if any(v == "3" and m.get("taux-de-refus") == "Failed" for v, p, m in analyses) else analyses)
      PY
    expect:
      equals: "refusé"
  - name: "Après coup, le manifeste et la production disent la même chose, sans livraison en cours ni échouée"
    run: |-
      m=$(grep -oE 'KORI_MODELE_VERSION, value: "[0-9]+"' k8s/api.yaml | grep -oE '[0-9]+' | head -n 1); s=$(curl -s http://127.0.0.1:8030/pret | python3 -c "import json, sys; print(json.load(sys.stdin)['version'])"); echo "$(kubectl --context kind-kori -n kori get rollout kori-api -o jsonpath='{.status.stableRS} {.status.currentPodHash} {.status.abort}' | awk '{print ($1 == $2 && $3 != "true") ? "stable" : "livraison en cours ou échouée"}') $([ "$m" = "$s" ] && [ "$m" != 3 ] && echo cohérent || echo "manifeste v$m, API v$s")"
    expect:
      equals: "stable cohérent"
hints:
  - "« manifeste v2, API v3 » : le pod du canari refusé n'a pas encore disparu. Attends une trentaine de secondes, et valide de nouveau."
  - "La version 3 a réussi son canari ? Vérifie successCondition (result[0] <= 0.30), et que le trafic tourne : kubectl -n kori logs deployment/trafic."
  - "« Degraded » à la fin : normal tant que k8s/api.yaml demande la version 3. Remets la version 2 et applique."
  - "Une version 4 au lieu de 3 : tu as lancé un entraînement de plus. Repars d'un registre vide, ou adapte tes livraisons ; les vérifications attendent la version 3 équilibrée."
---

Un collègue propose d'équilibrer les classes : « il y a peu de défauts, le modèle les apprendra mieux ». Entraîne sa version :

```bash
cd ~/kori-k8s
job=$(sed 's#donnees/prets.csv\]#donnees/prets_v2.csv, --equilibrer]#' entrainement/job.yaml | kubectl create -f - -o name)
kubectl -n kori wait --for=condition=complete "$job" --timeout=5m
kubectl -n kori logs "$job" | tail -n 2
```

AUC : 0,807, contre 0,808 pour la version 2. Dans la tolérance de n'importe quelle barrière. Livre-la :

```bash
cd ~/kori-k8s
sed -i 's/KORI_MODELE_VERSION, value: "2"/KORI_MODELE_VERSION, value: "3"/' k8s/api.yaml
kubectl apply -f k8s/api.yaml
kubectl -n kori get rollout kori-api -w
```

En moins de deux minutes, le Rollout passe à `Degraded`, et **tout le trafic revient à la version 2**, en une trentaine de secondes. Cherche pourquoi :

```bash
kubectl -n kori get rollout kori-api -o jsonpath='{.status.message}'; echo
kubectl -n kori get analysisrun -o jsonpath='{range .items[*]}{.metadata.name} {.status.phase} {.status.metricResults[*].measurements[*].value}{"\n"}{end}'
```

Le canari refusait près de la moitié des clients, contre 19 % pour la version 2 au même endroit. Un quart du trafic l'a subi pendant une minute et demie, au lieu de tout le trafic pendant des jours.

Il reste un écart : ton fichier demande la version 3, le cluster sert la 2. Remets le manifeste d'accord avec la réalité :

```bash
cd ~/kori-k8s
sed -i 's/KORI_MODELE_VERSION, value: "3"/KORI_MODELE_VERSION, value: "2"/' k8s/api.yaml
kubectl apply -f k8s/api.yaml
kubectl -n kori get rollout kori-api
```

Le pod du canari refusé vit encore une trentaine de secondes, et peut répondre à quelques demandes : attends qu'il disparaisse de `kubectl -n kori get pods -l app=kori-api` avant de valider.

> Le modèle équilibré n'est pas « mauvais » : il lui faudrait un autre **seuil**. Modèle et seuil forment un tout, et se livrent ensemble. Et 19 %, c'est plus que les 16 % annoncés hors ligne : sur une minute et un seul pod, une mesure fluctue. D'où un seuil d'alerte à 30 %, plusieurs relevés, et un échec toléré.
