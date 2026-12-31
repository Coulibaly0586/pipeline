#!/usr/bin/env bash
# importer.sh <fichier> : importe une note par ligne (lignes vides et commentaires ignorés)
# shellcheck source=outils/lib.sh
source "$(dirname "$0")/lib.sh"

fichier="${1:-}"
[ -f "$fichier" ] || mourir "fichier introuvable : ${fichier:-(aucun)}"

compte=0
while IFS= read -r ligne; do
  [[ -z "$ligne" || "$ligne" == \#* ]] && continue
  "$(dirname "$0")/ajouter.sh" "$ligne" 2> /dev/null
  compte=$((compte + 1))
done < "$fichier"
echo "$compte notes importées"
