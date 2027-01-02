---
title: Réentraîner, et ne promouvoir que si c'est mieux
points: 60
checks:
  - name: "reentrainer.sh est exécutable"
    run: |-
      [ -x reentrainer.sh ] && echo exécutable
    expect:
      equals: "exécutable"
  - name: "donnees/prets_v2.csv : l'historique et la saison sèche, 5 500 prêts, un seul en-tête"
    run: |-
      echo "$(wc -l < donnees/prets_v2.csv | tr -d ' ') lignes, $(grep -c '^id_pret,' donnees/prets_v2.csv) en-tête"
    expect:
      equals: "5501 lignes, 1 en-tête"
  - name: "Le champion a été entraîné sur prets_v2.csv (même empreinte SHA-256), et promu par la barrière"
    run: |-
      r=$(curl -s 'http://127.0.0.1:5010/api/2.0/mlflow/registered-models/alias?name=risque-credit&alias=champion' | python3 -c "import json, sys; v = json.load(sys.stdin)['model_version']; print(v['run_id'], 'auc_evaluation' in {t['key'] for t in v.get('tags', [])})"); set -- $r; tag=$(curl -s "http://127.0.0.1:5010/api/2.0/mlflow/runs/get?run_id=$1" | python3 -c "import json, sys; print({t['key']: t['value'] for t in json.load(sys.stdin)['run']['data']['tags']}.get('donnees_sha256'))"); [ "$tag" = "$(sha256sum donnees/prets_v2.csv | cut -d' ' -f1)" ] && echo "prets_v2, promu : $2" || echo "le champion n'a pas été entraîné sur donnees/prets_v2.csv"
    expect:
      equals: "prets_v2, promu : True"
  - name: "Sur les prêts récents, le champion bat la version precedent d'au moins 0,01 d'AUC"
    run: |-
      docker compose run --rm -T entrainement python -c "
      import mlflow.sklearn, pandas as pd
      from sklearn.metrics import roc_auc_score
      d = pd.read_csv('donnees/evaluation_recente.csv')
      auc = lambda alias: roc_auc_score(d['defaut'], mlflow.sklearn.load_model('models:/risque-credit@' + alias).predict_proba(d)[:, 1])
      print(auc('champion') >= auc('precedent') + 0.01)" 2> /dev/null
    expect:
      equals: "True"
  - name: "L'API sert le champion"
    run: |-
      servie=$(curl -s http://127.0.0.1:8010/sante | python3 -c "import json, sys; print(json.load(sys.stdin)['version'])"); champion=$(curl -s 'http://127.0.0.1:5010/api/2.0/mlflow/registered-models/alias?name=risque-credit&alias=champion' | python3 -c "import json, sys; print(json.load(sys.stdin)['model_version']['version'])"); [ "$servie" = "$champion" ] && echo "champion servi" || echo "l'API sert v$servie, le champion est v$champion"
    expect:
      equals: "champion servi"
hints:
  - "5502 lignes, 2 en-têtes : le second fichier a gardé sa ligne d'en-tête (tail -n +2 la saute)."
  - "La promotion est refusée : vérifie que promouvoir.py évalue sur donnees/evaluation_recente.csv, pas sur evaluation.csv."
  - "Les tests doivent tourner sur prets_v2.csv : ci.sh passe KORI_DONNEES au conteneur."
---

Écris `reentrainer.sh` selon le cahier des charges, puis lance-le :

```bash
cd ~/kori
./reentrainer.sh
curl -s http://127.0.0.1:8010/sante; echo
```

Lis bien la ligne de la promotion : le nouveau modèle bat-il l'ancien sur les clients d'aujourd'hui, et de combien ?
