# Fonctions communes aux scénarios du cours Bash (machine jetable). Dossier courant : ~/memo-bash.
set -Eeuo pipefail
S="$(cd "$(dirname "${BASH_SOURCE[0]}")/solution" && pwd)"
trap 'echo "échec : ${BASH_SOURCE[0]##*/} ligne $LINENO : $BASH_COMMAND" >&2; tail -n 5 memo.log >&2 2> /dev/null || true' ERR
outil() { for o in "$@"; do install -m 755 "$S/outils/$o" "outils/$o"; done; }
