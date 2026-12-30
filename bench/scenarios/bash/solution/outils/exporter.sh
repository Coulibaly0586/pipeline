#!/usr/bin/env bash
# exporter.sh : les notes en CSV, sur la sortie standard
set -euo pipefail
# shellcheck source=outils/lib.sh
source "$(dirname "$0")/lib.sh"

notes=$(curl -sf "$(memo_url)/notes") || mourir "Mémo injoignable : $(memo_url)"
echo "date,texte"
jq -r '.[] | [.date, .texte] | @csv' <<< "$notes"
