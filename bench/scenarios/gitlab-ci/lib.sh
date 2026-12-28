# Fonctions communes aux scénarios du cours GitLab CI (machine jetable avec Docker).
# Dossier courant : ~/memo-gitlab (Mémo est dans memo/). Le contenu vient des blocs du cours.
set -Eeuo pipefail    # -E : le piège ERR vaut aussi dans les fonctions (diagnostic)
API=http://127.0.0.1:8929/api/v4
jeton() { grep '^GITLAB_TOKEN=' "$HOME/memo-gitlab/.env" | cut -d= -f2-; }
api() { local chemin="$1"; shift; curl -s "$API/$chemin" -H "PRIVATE-TOKEN: $(jeton)" "$@"; }

diagnostic() {
  # Court : le banc n'affiche que la fin de la sortie
  echo "--- diagnostic ---" >&2
  docker compose ps --format '{{.Service}} {{.Status}}' >&2 2> /dev/null || true
  [ -f .env ] && api "projects/root%2Fmemo/pipelines?per_page=3" 2> /dev/null | head -c 600 >&2 && echo >&2 || true
  # La fin du journal des jobs en échec du dernier pipeline (de memo et de stats)
  local projet p j
  for projet in memo stats; do
    p=$(api "projects/root%2F$projet/pipelines?per_page=1" 2> /dev/null | python3 -c "import json, sys; d=json.load(sys.stdin); print(d[0]['id'] if d else '')" 2> /dev/null) || continue
    [ -n "$p" ] || continue
    for j in $(api "projects/root%2F$projet/pipelines/$p/jobs" 2> /dev/null | python3 -c "import json, sys; [print(x['id']) for x in json.load(sys.stdin) if x['status'] == 'failed']" 2> /dev/null); do
      echo "[job $j de $projet]" >&2; api "projects/root%2F$projet/jobs/$j/trace" 2> /dev/null | tail -n 25 | cut -c1-200 >&2
    done
  done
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
statut_pipeline() {  # statut_pipeline <sha> [ref] [projet]
  local fin=$(( SECONDS + 600 )) s="" filtre="sha=$1"
  [ -n "${2:-}" ] && filtre="$filtre&ref=$2"
  while (( SECONDS < fin )); do
    s=$(api "projects/root%2F${3:-memo}/pipelines?$filtre&per_page=1" | python3 -c "import json, sys; d=json.load(sys.stdin); print(d[0]['status'] if d else 'absent')" 2> /dev/null || echo "?")
    case "$s" in success|failed|canceled|skipped|manual) echo "$s"; return 0 ;; esac
    sleep 5
  done
  echo "délai dépassé ($s)"
}
attendre_pipeline() {  # attendre_pipeline <sha> <statut attendu> [ref] [projet]
  local s; s=$(statut_pipeline "$1" "${3:-}" "${4:-}")
  [ "$s" = "$2" ] || { echo "pipeline de ${1:0:8} (${3:-toute ref}, ${4:-memo}) : $s, attendu $2" >&2; return 1; }
}

# Petites retouches de fichier, avec le contenu reçu sur l'entrée standard
remplacer_ligne() {  # remplacer_ligne <fichier> <ligne exacte>
  EDIT_CONTENT="$(cat)" python3 - "$1" "$2" <<'PY'
import os, sys
path, ligne = sys.argv[1:3]
lines = open(path, encoding="utf-8").read().split("\n")
i = lines.index(ligne)
lines[i:i + 1] = os.environ["EDIT_CONTENT"].rstrip("\n").split("\n")
open(path, "w", encoding="utf-8").write("\n".join(lines))
PY
}
inserer_apres_toutes() {  # inserer_apres_toutes <fichier> <ligne exacte> : après chaque occurrence
  EDIT_CONTENT="$(cat)" python3 - "$1" "$2" <<'PY'
import os, sys
path, repere = sys.argv[1:3]
ajout = os.environ["EDIT_CONTENT"].rstrip("\n").split("\n")
sortie = []
for ligne in open(path, encoding="utf-8").read().split("\n"):
    sortie.append(ligne)
    if ligne == repere:
        sortie.extend(ajout)
assert len(sortie) > len(open(path, encoding="utf-8").read().split("\n")), f"repère absent : {repere!r}"
open(path, "w", encoding="utf-8").write("\n".join(sortie))
PY
}
ajouter() {  # ajouter <fichier> : à la fin, après une ligne vide
  { printf '\n'; cat; } >> "$1"
}
dernier_commit() { git -C memo rev-parse HEAD; }
jeton_valide() { api user | grep -q '"username":"root"'; }
runner_en_ligne() { api "runners/all?status=online" | grep -q '"id"'; }
