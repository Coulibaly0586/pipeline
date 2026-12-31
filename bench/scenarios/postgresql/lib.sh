# Fonctions communes aux scénarios du cours PostgreSQL. Dossier courant : ~/memo-pg.
set -Eeuo pipefail
S="$(cd "$(dirname "${BASH_SOURCE[0]}")/solution" && pwd)"
trap 'echo "échec : ${BASH_SOURCE[0]##*/} ligne $LINENO : $BASH_COMMAND" >&2; docker compose --profile restauration logs --tail 6 >&2 2> /dev/null || true' ERR
block() { python3 "$BENCH_REPO/bench/block.py" postgresql "$@"; }
# Une requête sur le principal, ou sur un autre service
q() { docker compose exec -T db psql -U admin -d memo -v ON_ERROR_STOP=1 -tAc "$1"; }
qs() { docker compose --profile restauration exec -T "$1" psql -U admin -d memo -tAc "$2"; }
attendre_egal() {  # attendre_egal <valeur> <secondes> <commande…>
  local voulu="$1" fin=$(( SECONDS + $2 )); shift 2
  until [ "$("$@" 2> /dev/null)" = "$voulu" ]; do
    (( SECONDS < fin )) || { echo "« $* » ≠ « $voulu » (obtenu : $("$@" 2>&1 | head -c 300))" >&2; return 1; }
    sleep 2
  done
}
