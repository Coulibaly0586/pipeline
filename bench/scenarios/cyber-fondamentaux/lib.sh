# Fonctions communes aux scénarios du cours Fondamentaux de la cybersécurité. Dossier courant : ~/cyber-akwaba.
set -Eeuo pipefail
ICI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; S="$ICI/solution"; P="$ICI/projet"
trap 'echo "échec : ${BASH_SOURCE[0]##*/} ligne $LINENO : $BASH_COMMAND" >&2' ERR
block() { python3 "$BENCH_REPO/bench/block.py" cyber-fondamentaux "$@"; }
run_block() { local body; body=$(block "$@"); bash -euo pipefail -c "$body"; }

# regler <clé> <valeur JSON> : change un réglage du site (null le supprime)
regler() {
  python3 - "$1" "$2" <<'PY'
import json, sys
c = json.load(open("config/config.json", encoding="utf-8"))
c[sys.argv[1]] = json.loads(sys.argv[2])
json.dump({k: v for k, v in c.items() if v is not None}, open("config/config.json", "w", encoding="utf-8"), indent=2)
PY
}
code() { curl -s -o /dev/null -w '%{http_code}' "$@"; }
