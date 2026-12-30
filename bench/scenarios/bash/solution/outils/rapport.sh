#!/usr/bin/env bash
# rapport.sh : le rapport du jour, dans rapports/
set -euo pipefail
# shellcheck source=outils/lib.sh
source "$(dirname "$0")/lib.sh"

notes=$(curl -sf "$(memo_url)/notes") || mourir "Mémo injoignable : $(memo_url)"
sante=$("$(dirname "$0")/sante.sh" || true)
nombre=$(jq length <<< "$notes")
derniere=$(jq -r '.[-1].texte // "aucune"' <<< "$notes")
longue=$(jq '[.[].texte | length] | max // 0' <<< "$notes")

dossier="$(dirname "$0")/../rapports"
mkdir -p "$dossier"
fichier="$dossier/rapport-$(date +%F).md"
cat > "$fichier" <<EOF
# Rapport Mémo du $(date +%F)

- Santé : $sante
- Notes : $nombre
- Dernière note : $derniere
- Plus longue note : $longue caractères
EOF
journal INFO "rapport : $fichier"
