#!/usr/bin/env bash
# reentrainer.sh : l'historique + la saison sèche étiquetée, puis la CI, puis l'API recharge le champion
set -euo pipefail
cd "$(dirname "$0")"
# Un seul en-tête : celui du premier fichier
{ cat donnees/prets.csv; tail -n +2 donnees/saison_seche_etiquetee.csv; } > donnees/prets_v2.csv
sha256sum donnees/prets_v2.csv
./ci.sh donnees/prets_v2.csv donnees/evaluation_recente.csv
curl -sf -X POST http://127.0.0.1:8010/recharger
echo
