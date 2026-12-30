#!/usr/bin/env bash
# sauvegarder.sh : sauvegarde les notes de Mémo, sans jamais laisser de déchets
set -euo pipefail
# shellcheck source=outils/lib.sh
source "$(dirname "$0")/lib.sh"

# Une seule sauvegarde à la fois : le verrou est rendu à la sortie, même en cas d'erreur
exec 9> /tmp/memo-sauvegarde.lock
flock -n 9 || mourir "une sauvegarde est déjà en cours"

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

curl -sf "$(memo_url)/notes" > "$tmp/notes.json" || mourir "Mémo injoignable : $(memo_url)"
python3 -m json.tool "$tmp/notes.json" > /dev/null || mourir "la réponse de Mémo n'est pas du JSON"

dossier="$(dirname "$0")/../sauvegardes"
mkdir -p "$dossier"
cible="$dossier/notes-$(date +%Y%m%d-%H%M%S).json"
mv "$tmp/notes.json" "$cible"
journal INFO "sauvegarde : $cible"
