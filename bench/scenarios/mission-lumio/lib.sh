# Fonctions communes aux scénarios de la mise en situation Lumio (machine jetable avec Docker).
# Dossier courant : ~/lumio. La solution de référence est dans solution/ ; le reste vient des blocs.
set -Eeuo pipefail    # -E : le piège ERR vaut aussi dans les fonctions (diagnostic)
S="$(cd "$(dirname "${BASH_SOURCE[0]}")/solution" && pwd)"
diagnostic() {
  # Court et dans cet ordre : le banc n'affiche que les 3000 derniers caractères
  echo "--- diagnostic ---" >&2
  docker compose ps -a --format '{{.Service}} {{.State}} {{.Status}}' >&2 2> /dev/null || true
  curl -s http://127.0.0.1:9096/api/v1/rules 2> /dev/null | python3 -c "import json, sys; print([(r['name'], r['state']) for g in json.load(sys.stdin)['data']['groups'] for r in g['rules']])" >&2 2> /dev/null || true
  docker compose logs --tail 5 memo >&2 2> /dev/null || true
}
trap 'diagnostic; echo "échec : ${BASH_SOURCE[0]##*/} ligne $LINENO : $BASH_COMMAND" >&2' ERR
block() { python3 "$BENCH_REPO/bench/block.py" mission-lumio "$@"; }
run_block() { local body; body=$(block "$@" | sed 's/docker compose exec /docker compose exec -T /g'); bash -euo pipefail -c "$body"; }

attendre_egal() {  # attendre_egal <valeur> <secondes> <commande…>
  local voulu="$1" fin=$(( SECONDS + $2 )); shift 2
  until [ "$("$@" 2> /dev/null)" = "$voulu" ]; do
    (( SECONDS < fin )) || { echo "« $* » ≠ « $voulu » (obtenu : $("$@" 2>&1 | head -c 300))" >&2; return 1; }
    sleep 3
  done
}

# L'état d'une alerte dans Prometheus : inactive, pending ou firing
etat_alerte() {
  curl -s http://127.0.0.1:9096/api/v1/rules | python3 -c "import json, sys; print(*[r['state'] for g in json.load(sys.stdin)['data']['groups'] for r in g['rules'] if r['name'] == sys.argv[1]])" "$1"
}
requete() {  # la première valeur d'une requête PromQL
  curl -sG http://127.0.0.1:9096/api/v1/query --data-urlencode "query=$1" | python3 -c "import json, sys; r = json.load(sys.stdin)['data']['result']; print(r[0]['value'][1] if r else '')"
}
nb_notes() { curl -s http://127.0.0.1:8096/notes | python3 -c "import json, sys; print(len(json.load(sys.stdin)))"; }
attendre_memo() { attendre_egal ok 120 sh -c "curl -sf http://127.0.0.1:8096/sante > /dev/null && echo ok"; }
noter() { mkdir -p livrables; echo "- $(date +%H:%M) $*" >> livrables/main-courante.md; }
