# Fonctions communes aux scénarios du cours Nginx (machine jetable avec Docker). Dossier courant : ~/memo-nginx.
set -Eeuo pipefail
S="$(cd "$(dirname "${BASH_SOURCE[0]}")/solution" && pwd)"
trap 'echo "échec : ${BASH_SOURCE[0]##*/} ligne $LINENO : $BASH_COMMAND" >&2; docker compose logs --tail 10 proxy >&2 2> /dev/null || true' ERR
block() { python3 "$BENCH_REPO/bench/block.py" nginx "$@"; }
run_block() { local body; body=$(block "$@" | sed 's/docker compose exec /docker compose exec -T /g'); bash -euo pipefail -c "$body"; }

# Teste puis recharge la configuration, sans redémarrer le conteneur
recharger() {
  docker compose exec -T proxy nginx -t
  docker compose exec -T proxy nginx -s reload
  sleep 1
}

attendre() {  # attendre <url> [secondes]
  for _ in $(seq "${2:-60}"); do curl -sf -o /dev/null "$1" && return 0; sleep 1; done
  echo "$1 ne répond pas" >&2; return 1
}
