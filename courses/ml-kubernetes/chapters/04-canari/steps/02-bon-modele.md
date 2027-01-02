---
title: Livrer la version 2
points: 35
checks:
  - name: "L'analyse juge aussi la latence : une mesure latence-p95, sous 0,5 seconde"
    run: |-
      kubectl --context kind-kori -n kori get analysistemplate refus-du-canari -o json | python3 -c "
      import json, sys
      m = {x['name']: x for x in json.load(sys.stdin)['spec']['metrics']}
      l = m.get('latence-p95')
      q = l['provider']['prometheus']['query'] if l else ''
      print('taux-de-refus' in m, 'histogram_quantile' in q and '0.95' in q and 'args.canari' in q, '0.5' in l.get('successCondition', '') if l else False)"
    expect:
      equals: "True True True"
  - name: "La version 2 a réussi son analyse de canari, sur les deux mesures"
    run: |-
      python3 - <<'PY'
      import json, subprocess
      k = lambda *a: json.loads(subprocess.run(["kubectl", "--context", "kind-kori", "-n", "kori", "get", *a, "-o", "json"], capture_output=True, text=True).stdout)["items"]
      cle = "rollouts-pod-template-hash"
      version = {r["metadata"]["labels"].get(cle): next(e["value"] for e in r["spec"]["template"]["spec"]["containers"][0]["env"] if e["name"] == "KORI_MODELE_VERSION") for r in k("rs", "-l", "app=kori-api")}
      analyses = [(version.get(a["metadata"]["labels"].get(cle)), a["status"]["phase"], {m["name"]: m["phase"] for m in a["status"].get("metricResults", [])}) for a in k("analysisrun")]
      print("réussie" if any(v == "2" and p == "Successful" and m.get("taux-de-refus") == m.get("latence-p95") == "Successful" for v, p, m in analyses) else analyses)
      PY
    expect:
      equals: "réussie"
hints:
  - "La latence : histogram_quantile(0.95, sum by (le) (rate(kori_prediction_secondes_bucket{empreinte=\"{{args.canari}}\"}[1m])))."
  - "« no such host » ou « server misbehaving » dans le message du Rollout : l'adresse de Prometheus doit contenir son namespace, prometheus.kori."
  - "Après un échec, réappliquer le même manifeste ne relance rien : reviens à la version précédente, applique, puis livre de nouveau."
---

**À toi** : ajoute à l'`AnalysisTemplate` une seconde mesure, `latence-p95`, au même rythme que la première (`initialDelay`, `interval`, `count`, `failureLimit`). Elle réussit si 95 % des prédictions du canari prennent **moins de 0,5 seconde**. L'API expose l'histogramme `kori_prediction_secondes`. Applique le fichier.

Puis livre la version 2, celle du réentraînement. Livrer, c'est changer **une ligne** :

```bash
cd ~/kori-k8s
sed -i 's/KORI_MODELE_VERSION, value: "1"/KORI_MODELE_VERSION, value: "2"/' k8s/api.yaml
kubectl apply -f k8s/api.yaml
kubectl -n kori get rollout kori-api -w
```

Compte trois à quatre minutes. Pendant ce temps, dans un autre terminal :

```bash
kubectl -n kori get pods -l app=kori-api                 # un seul pod de la nouvelle version
kubectl -n kori logs deployment/trafic --tail=3          # qui sert les clients, minute par minute
kubectl -n kori get analysisrun                          # le jugement en cours
```

Dans les journaux du trafic, tu verras passer une ligne comme celle-ci, puis la version 2 prendre toute la place :

```text
899 demandes, 0 erreurs, p95 18 ms, refus 15 %, servies par : v1 74 %, v2 26 %
```
