#!/usr/bin/env bash
# Contre-test : réentraîné et promu, mais le seuil n'est pas recalculé (le jalon 5 doit échouer)
source "$(dirname "$0")/lib.sh"
D="donnees/transactions.csv donnees/campagne_etiquetee.csv"
outil python entrainement/entrainer.py --algo logistique --donnees $D
# La logistique recule sur l'USSD : la barrière la refuse
if outil python entrainement/promouvoir.py "$(version_de logistique "${D/ /,}")" --evaluation donnees/evaluation_recente.csv; then
  echo "la barrière a promu la logistique réentraînée" >&2; exit 1
fi
outil python entrainement/entrainer.py --algo boosting --donnees $D
outil python entrainement/promouvoir.py "$(version_de boosting "${D/ /,}")" --evaluation donnees/evaluation_recente.csv
recharger
