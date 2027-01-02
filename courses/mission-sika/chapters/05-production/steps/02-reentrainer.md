---
title: Réentraîner, et remettre en service
points: 90
checks:
  - name: "Le champion a été entraîné avec les fraudes de la campagne (campagne_etiquetee.csv dans ses données)"
    run: |-
      r=$(curl -s 'http://127.0.0.1:5020/api/2.0/mlflow/registered-models/alias?name=detection-fraude&alias=champion' | python3 -c "import json, sys; print(json.load(sys.stdin)['model_version']['run_id'])"); curl -s "http://127.0.0.1:5020/api/2.0/mlflow/runs/get?run_id=$r" | python3 -c "import json, sys; d = {p['key']: p['value'] for p in json.load(sys.stdin)['run']['data']['params']}.get('donnees', ''); print('avec la campagne' if 'campagne_etiquetee' in d else d)"
    expect:
      equals: "avec la campagne"
  - name: "Il a passé la barrière (étiquette pr_auc_evaluation), et l'ancien champion reste disponible sous l'alias precedent"
    run: |-
      python3 - <<'PY'
      import json, urllib.request as u
      B = "http://127.0.0.1:5020/api/2.0/mlflow/registered-models/alias?name=detection-fraude&alias="
      c = json.load(u.urlopen(B + "champion"))["model_version"]
      try:
          p = json.load(u.urlopen(B + "precedent"))["model_version"]["version"]
      except Exception:
          p = None
      tags = {t["key"] for t in c.get("tags", [])}
      print("barrière passée, precedent v" + p if "pr_auc_evaluation" in tags and p and p != c["version"]
            else f"étiquettes {sorted(tags)}, precedent {p}")
      PY
    expect:
      matches: '^barrière passée, precedent v[0-9]+$'
  - name: "Le seuil a été recalculé pour ce champion, sur les transactions récentes"
    run: |-
      c=$(curl -s 'http://127.0.0.1:5020/api/2.0/mlflow/registered-models/alias?name=detection-fraude&alias=champion' | python3 -c "import json, sys; print(json.load(sys.stdin)['model_version']['version'])"); echo "$(grep -cE '^modele_version: *'"$c"'( |$)' decision.yaml) $(grep -cE '^evaluation: *donnees/evaluation_recente\.csv' decision.yaml)"
    expect:
      equals: "1 1"
  - name: "L'API sert le nouveau champion, avec le nouveau seuil"
    run: |-
      c=$(curl -s 'http://127.0.0.1:5020/api/2.0/mlflow/registered-models/alias?name=detection-fraude&alias=champion' | python3 -c "import json, sys; print(json.load(sys.stdin)['model_version']['version'])"); s=$(sed -n 's/^seuil: *\([0-9.]*\).*/\1/p' decision.yaml); curl -s http://127.0.0.1:8020/sante | python3 -c "
      import json, sys
      d = json.load(sys.stdin)
      print('nouveau champion en service' if str(d.get('version')) == '$c' and abs(float(d.get('seuil', -1)) - float('$s')) < 1e-9 else d)"
    expect:
      equals: "nouveau champion en service"
  - name: "Rejouée avec le nouveau champion, la campagne ne déclenche plus l'alerte (code 0)"
    run: |-
      c=$(curl -s 'http://127.0.0.1:5020/api/2.0/mlflow/registered-models/alias?name=detection-fraude&alias=champion' | python3 -c "import json, sys; print(json.load(sys.stdin)['model_version']['version'])"); o=$(docker compose run --rm -T --no-deps outils python entrainement/performance_reelle.py --issues donnees/issues_lot_campagne.csv --version "$c" 2>&1); r=$?; echo "code $r | $(tail -n 1 <<< "$o" | cut -c1-160)" | sed 's/ | .*rappel/ | rappel/'
    expect:
      matches: '^code 0 \| '
hints:
  - "La barrière refuse la régression logistique réentraînée ? Lis le motif : elle recule sur un canal. La campagne frappe « application ET soir » : une interaction, qu'un boosting capte bien mieux. Remets les deux algorithmes en concurrence."
  - "Juge les candidats sur les transactions récentes : promouvoir.py <version> --evaluation donnees/evaluation_recente.csv."
  - "Recalcule le seuil sur les mêmes données : choisir_seuil.py --evaluation donnees/evaluation_recente.csv. Puis curl -X POST http://127.0.0.1:8020/recharger."
  - "« aucune décision de la version N » : renvoie le lot de la campagne à l'API après le rechargement, pour que le nouveau champion le note."
---

L'alerte est tombée : le modèle ne fait plus son travail. L'équipe fraude a étiqueté 6 000 transactions de la campagne (`donnees/campagne_etiquetee.csv`) et préparé 8 000 transactions récentes pour évaluer (`donnees/evaluation_recente.csv`).

Remets un bon modèle en service, **sans rien contourner** :

1. **réentraîne** sur l'historique **et** la campagne (`--donnees donnees/transactions.csv donnees/campagne_etiquetee.csv`), avec chaque algorithme ;
2. présente chaque candidat à la **barrière**, évalués sur les transactions **récentes** ; lis ses motifs quand elle refuse ;
3. **recalcule le seuil** du nouveau champion, sur les mêmes transactions récentes ;
4. **recharge** l'API, sans la redémarrer, et vérifie `/sante` ;
5. **rejoue** le lot de la campagne, et juge-le avec le nouveau champion (`--version`) ;
6. commite (`decision.yaml` a changé : c'est une mise en production, elle doit laisser une trace dans Git).

Compare les deux rappels et les deux montants perdus sur le même lot : c'est le chiffre le plus important de ton compte rendu.

> En cas de problème après la mise en service, le retour arrière tient en trois gestes : l'alias `champion` sur la version `precedent`, l'ancien `decision.yaml` (Git s'en souvient), et `/recharger`. Écris-les dans le runbook, au jalon suivant.
