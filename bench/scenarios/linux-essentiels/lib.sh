# Fonctions communes aux scénarios du cours Linux (machine jetable : sudo sans mot de passe).
# Le dossier courant est ~/serveur, le dossier de travail de l'élève.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

# Un bloc de code du cours : block <chapitre/steps/étape.md> <langage> [n]
block() { python3 "$BENCH_REPO/bench/block.py" linux-essentiels "$@"; }

wait_http() {
  for _ in $(seq 1 30); do curl -sf -o /dev/null "$1" && return 0; sleep 1; done
  echo "pas de réponse : $1" >&2; return 1
}

# Exécute un bloc bash du cours comme dans le terminal d'un élève :
# un bash normal, sans set -e ni pipefail (sinon « awk … | head » échouerait sur SIGPIPE)
run_block() {
  local body
  body=$(block "$@")
  bash -c "$body"
}
