#!/usr/bin/env bash
# ajouter.sh "texte" : ajoute une note à Mémo
# shellcheck source=outils/lib.sh
source "$(dirname "$0")/lib.sh"

if [ "$#" -ne 1 ]; then
  echo "usage : $0 \"texte de la note\"" >&2
  exit 2
fi

corps=$(jq -n --arg texte "$1" '{texte: $texte}')
curl -sf -o /dev/null -X POST -d "$corps" "$(memo_url)/notes" || mourir "Mémo a refusé la note : $(memo_url)"
journal INFO "note ajoutée"
