# Fonctions communes aux scénarios du cours GitLab CI (machine jetable avec Docker).
# Dossier courant : ~/memo-gitlab (Mémo est dans memo/). Le contenu vient des blocs du cours.
set -euo pipefail
API=http://127.0.0.1:8929/api/v4
jeton() { grep '^GITLAB_TOKEN=' "$HOME/memo-gitlab/.env" | cut -d= -f2-; }
api() { local chemin="$1"; shift; curl -s "$API/$chemin" -H "PRIVATE-TOKEN: $(jeton)" "$@"; }

diagnostic() {
  # Court : le banc n'affiche que la fin de la sortie
  echo "--- diagnostic ---" >&2
  docker compose ps --format '{{.Service}} {{.Status}}' >&2 2> /dev/null || true
  [ -f .env ] && api "projects/root%2Fmemo/pipelines?per_page=3" 2> /dev/null | head -c 600 >&2 && echo >&2 || true
  echo "[runner]" >&2; docker compose logs --tail 8 --no-log-prefix runner 2>&1 | cut -c1-250 >&2 || true
}
trap 'diagnostic; echo "échec : ${BASH_SOURCE[0]##*/} ligne $LINENO : $BASH_COMMAND" >&2' ERR
block() { python3 "$BENCH_REPO/bench/block.py" gitlab-ci "$@"; }
# Les blocs du cours tapent « docker compose exec » pour un terminal : le banc n'en a pas (-T)
run_block() {
  local body
  body=$(block "$@" | sed -E 's/docker compose exec (-T )?/docker compose exec -T /g')
  bash -euo pipefail -c "$body"
}

# Une identité Git pour les commits du banc (la machine est neuve)
git config --global user.name > /dev/null 2>&1 || git config --global user.name "Banc d'essai"
git config --global user.email > /dev/null 2>&1 || git config --global user.email "banc@example.com"

# attendre_cmd <secondes> <commande…> : jusqu'à ce que la commande réussisse
attendre_cmd() {
  local fin=$(( SECONDS + $1 )); shift
  until "$@" > /dev/null 2>&1; do
    (( SECONDS < fin )) || { echo "« $* » échoue toujours" >&2; return 1; }
    sleep 5
  done
}

# Le statut final du pipeline d'un commit (attend qu'il soit terminé)
statut_pipeline() {  # statut_pipeline <sha> [secondes]
  local fin=$(( SECONDS + ${2:-600} )) s=""
  while (( SECONDS < fin )); do
    s=$(api "projects/root%2Fmemo/pipelines?sha=$1&per_page=1" | python3 -c "import json, sys; d=json.load(sys.stdin); print(d[0]['status'] if d else 'absent')" 2> /dev/null || echo "?")
    case "$s" in success|failed|canceled|skipped|manual) echo "$s"; return 0 ;; esac
    sleep 5
  done
  echo "délai dépassé ($s)"
}
attendre_pipeline() {  # attendre_pipeline <sha> <statut attendu>
  local s; s=$(statut_pipeline "$1")
  [ "$s" = "$2" ] || { echo "pipeline de ${1:0:8} : $s, attendu $2" >&2; return 1; }
}
dernier_commit() { git -C memo rev-parse HEAD; }
jeton_valide() { api user | grep -q '"username":"root"'; }
runner_en_ligne() { api "runners/all?status=online" | grep -q '"id"'; }
