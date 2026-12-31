# Fonctions communes aux scénarios du cours Python pour le DevOps. Dossier courant : ~/memo-py.
set -Eeuo pipefail
S="$(cd "$(dirname "${BASH_SOURCE[0]}")/solution" && pwd)"
trap 'echo "échec : ${BASH_SOURCE[0]##*/} ligne $LINENO : $BASH_COMMAND" >&2; tail -n 5 memo.log exporteur.log >&2 2> /dev/null || true' ERR
attendre() {  # attendre <url> [secondes]
  for _ in $(seq "${2:-30}"); do curl -sf -o /dev/null "$1" && return 0; sleep 1; done
  echo "$1 ne répond pas" >&2; return 1
}
