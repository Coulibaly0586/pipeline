---
title: Livrer un modèle par un commit
points: 30
checks:
  - name: "La version 4 existe : entraînée sur prets_v2.csv, avec la graine 7, sans équilibrage"
    run: |-
      r=$(curl -s "http://127.0.0.1:5030/api/2.0/mlflow/model-versions/get?name=risque-credit&version=4" | python3 -c "import json, sys; print(json.load(sys.stdin)['model_version']['run_id'])"); curl -s "http://127.0.0.1:5030/api/2.0/mlflow/runs/get?run_id=$r" | python3 -c "import json, sys; p = {p['key']: p['value'] for p in json.load(sys.stdin)['run']['data']['params']}; print(p['donnees'], p['graine'], p['equilibrer'])"
    expect:
      equals: "donnees/prets_v2.csv 7 False"
  - name: "Un commit a livré la version 4, et c'est Git qui le dit"
    run: |-
      git log origin/main --format=%h -S'KORI_MODELE_VERSION, value: "4"' -- k8s/api.yaml | grep -c .
    expect:
      gt: 0
  - name: "Elle a réussi son canari, et sert tous les clients"
    run: |-
      python3 - <<'PY'
      import json, subprocess
      k = lambda *a: json.loads(subprocess.run(["kubectl", "--context", "kind-kori", "-n", "kori", "get", *a, "-o", "json"], capture_output=True, text=True).stdout)["items"]
      cle = "rollouts-pod-template-hash"
      version = {r["metadata"]["labels"].get(cle): next(e["value"] for e in r["spec"]["template"]["spec"]["containers"][0]["env"] if e["name"] == "KORI_MODELE_VERSION") for r in k("rs", "-l", "app=kori-api")}
      analyses = [(version.get(a["metadata"]["labels"].get(cle)), a["status"]["phase"], {m["name"]: m["phase"] for m in a["status"].get("metricResults", [])}) for a in k("analysisrun")]
      import urllib.request as u
      servie = json.load(u.urlopen("http://127.0.0.1:8030/pret"))["version"]
      print("canari réussi" if any(v == "4" and p == "Successful" for v, p, m in analyses) else analyses, "| version servie", servie)
      PY
    expect:
      equals: "canari réussi | version servie 4"
hints:
  - "Le Job d'entraînement est celui du chapitre 1, avec d'autres arguments : --donnees donnees/prets_v2.csv --graine 7."
  - "Livrer : modifier k8s/api.yaml, commiter, pousser. Aucun kubectl apply."
  - "Une version 5 au lieu de 4 : tu as lancé un entraînement de plus. Repars d'un registre vide, ou supprime la version en trop et réentraîne."
---

1. Entraîne une nouvelle version du modèle sur `prets_v2.csv`, avec la graine 7 : ce sera la version 4. Un entraînement est une action ponctuelle : ce Job se crée à la main, comme aux chapitres 1 et 4.
2. Livre-la **par Git** : une ligne dans `k8s/api.yaml`, un commit dont le message dit pourquoi, un `git push`.
3. Regarde Argo CD puis Rollouts faire le reste :

```bash
kubectl -n argocd annotate application kori argocd.argoproj.io/refresh=normal --overwrite   # ne pas attendre 3 minutes
kubectl -n argocd get application kori
kubectl -n kori get rollout kori-api -w
```
