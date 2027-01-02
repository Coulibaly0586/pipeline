#!/usr/bin/env bash
# Chapitre 5 : les métriques, Prometheus et son alerte, puis la dérive de la saison sèche
source "$(dirname "$0")/lib.sh"
E=05-surveiller/steps
block 04-automatiser/steps/02-barriere.md python 0 > entrainement/promouvoir.py   # après le contre-test
poser_alias champion "$(version_de boosting donnees/prets.csv)"
cp "$S/api/requirements.txt" api/requirements.txt
contient api/requirements.txt $E/01-metriques.md text 0
cp "$S/api/service.py" api/service.py
for i in 0 1 2; do contient api/service.py $E/01-metriques.md python $i; done
mkdir -p observabilite
block $E/01-metriques.md yaml 0 > observabilite/prometheus.yml
block $E/01-metriques.md yaml 1 > observabilite/alertes.yml
cp "$S/compose-final.yaml" compose.yaml
contient compose.yaml $E/01-metriques.md yaml 2
docker compose up -d --build --wait
python3 envoyer_lot.py donnees/lot_normal.csv
python3 envoyer_lot.py donnees/lot_saison_seche.csv
cible_up() { curl -s http://127.0.0.1:9095/api/v1/query --data-urlencode 'query=up{job="kori-api"}' | grep -q '"1"\]'; }
attendre_cmd 60 cible_up
cp "$S/derive.py" entrainement/derive.py                  # le script du cours, avec l'exercice (psi_categoriel) fait
contient entrainement/derive.py $E/02-derive.md python 0 2> /dev/null || true
grep -q 'raise NotImplementedError' entrainement/derive.py && { echo "derive.py : l'exercice n'est pas fait" >&2; exit 1; }
# La saison sèche vient d'être envoyée : la dérive est attendue (code 1)
if outil python entrainement/derive.py donnees/prets.csv journal/predictions.jsonl --dernieres 400; then
  echo "aucune dérive détectée sur la saison sèche" >&2; exit 1
fi
# Le mode shadow : la logistique observée sur le lot ordinaire, puis l'alias retiré
for i in 0 1 2; do contient api/service.py $E/03-shadow.md python $i; done
cp "$S/comparer_shadow.py" entrainement/comparer_shadow.py
contient entrainement/comparer_shadow.py $E/03-shadow.md python 3
poser_alias candidat "$(version_de logistique donnees/prets.csv)" && recharger
curl -sf http://127.0.0.1:8010/sante | grep -q '"candidat":[0-9]'
python3 envoyer_lot.py donnees/lot_normal.csv
outil python entrainement/comparer_shadow.py journal/predictions.jsonl
curl -sf -X DELETE -H 'Content-Type: application/json' -d '{"name": "risque-credit", "alias": "candidat"}' "$M/registered-models/alias" > /dev/null
recharger
# La vraie performance, avec l'exercice (l'alerte de calibration) fait
cp "$S/performance_reelle.py" entrainement/performance_reelle.py
contient entrainement/performance_reelle.py $E/04-performance.md python 0
outil python entrainement/performance_reelle.py journal/predictions.jsonl donnees/issues_lot_normal.csv

