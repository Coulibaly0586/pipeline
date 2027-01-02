#!/usr/bin/env bash
# Chapitre 3 : l'API de scoring, son journal, un champion qui change et revient
source "$(dirname "$0")/lib.sh"
E=03-servir/steps
meilleur=$(version_de boosting donnees/prets.csv)
poser_alias champion "$meilleur"                        # après le contre-test
mkdir -p api journal cache
block $E/01-api.md text 0 > api/requirements.txt
block $E/01-api.md dockerfile 0 > api/Dockerfile
block $E/01-api.md python 0 > api/service.py
# L'exercice : le montant plafonné à 5 000 000 F CFA
sed -i 's/montant_pret_fcfa: int = Field(gt=0)$/montant_pret_fcfa: int = Field(gt=0, le=5_000_000)/' api/service.py
grep -q 'le=5_000_000' api/service.py
cp "$S/compose-03.yaml" compose.yaml
contient compose.yaml $E/01-api.md yaml 0
docker compose up -d --build --wait
python3 envoyer_lot.py donnees/lot_normal.csv
poser_alias champion "$(version_de logistique donnees/prets.csv)" && recharger
poser_alias champion "$meilleur" && recharger
# Le mode par lots, avec l'exercice (--seuil) fait
cp "$S/noter_lot.py" entrainement/noter_lot.py
contient entrainement/noter_lot.py $E/04-lots.md python 0
docker compose run --rm -T entrainement python entrainement/noter_lot.py donnees/lot_normal.csv
