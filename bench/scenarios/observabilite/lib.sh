# Fonctions communes aux scénarios du cours Observabilité (machine jetable avec Docker).
# Dossier courant : ~/memo-obs. Le contenu des fichiers vient des blocs du cours.
set -euo pipefail
diagnostic() {
  # Court : le banc n'affiche que la fin de la sortie. Seulement à partir du chapitre 7 (Tempo).
  docker compose ps --services 2> /dev/null | grep -q '^tempo$' || return 0
  echo "--- diagnostic ---" >&2
  curl -sG http://127.0.0.1:3200/api/search --data-urlencode 'q={ resource.service.name = "memo" }' --data-urlencode 'limit=2' 2>&1 | head -c 400 >&2; echo >&2
  docker compose exec -T memo env 2> /dev/null | grep '^OTEL_' >&2 || true
  for s in memo alloy tempo; do echo "[$s]" >&2; docker compose logs --tail 6 --no-log-prefix $s 2>&1 | cut -c1-250 >&2; done
}
trap 'diagnostic; echo "échec : ${BASH_SOURCE[0]##*/} ligne $LINENO : $BASH_COMMAND" >&2' ERR
block() { python3 "$BENCH_REPO/bench/block.py" observabilite "$@"; }
run_block() { local body; body=$(block "$@"); bash -euo pipefail -c "$body"; }

# Remplace dans un fichier un passage exact (argument 2) par le contenu reçu sur l'entrée standard
remplacer() {
  EDIT_CONTENT="$(cat)" python3 - "$1" "$2" <<'PY'
import os, sys
path, old = sys.argv[1:3]
text = open(path, encoding="utf-8").read()
assert old in text, f"passage introuvable dans {path} : {old!r}"
open(path, "w", encoding="utf-8").write(text.replace(old, os.environ["EDIT_CONTENT"].rstrip("\n") + "\n", 1))
PY
}

# Insère le contenu reçu avant la première ligne exactement égale au repère, suivi d'une ligne vide
inserer_avant() {
  EDIT_CONTENT="$(cat)" python3 - "$1" "$2" <<'PY'
import os, sys
path, marker = sys.argv[1:3]
lines = open(path, encoding="utf-8").read().split("\n")
i = lines.index(marker)
lines[i:i] = os.environ["EDIT_CONTENT"].rstrip("\n").split("\n") + [""]
open(path, "w", encoding="utf-8").write("\n".join(lines))
PY
}

attendre() {  # attendre <url> [motif] [secondes]
  local motif="${2:-}" fin=$(( SECONDS + ${3:-120} ))
  until out=$(curl -sf "$1" 2> /dev/null) && grep -q -- "$motif" <<< "$out"; do
    (( SECONDS < fin )) || { echo "$1 : « $motif » absent après ${3:-120} s" >&2; return 1; }
    sleep 2
  done
}

# Attend qu'une requête PromQL (ou LogQL, avec loki) renvoie une valeur > 0
valeur() {
  local base="$1" requete="$2"
  curl -sG "$base/api/v1/query" --data-urlencode "query=$requete" 2> /dev/null \
    | python3 -c "import json,sys; r=json.load(sys.stdin)['data']['result']; print(r[0]['value'][1] if r else 0)" 2> /dev/null || echo 0
}
attendre_valeur() {  # attendre_valeur <prometheus|loki> <requête> [secondes]
  local base fin=$(( SECONDS + ${3:-180} ))
  [ "$1" = loki ] && base=http://127.0.0.1:3100/loki || base=http://127.0.0.1:9090
  until python3 -c "import sys; sys.exit(0 if float('$(valeur "$base" "$2")') > 0 else 1)"; do
    (( SECONDS < fin )) || { echo "$1 : « $2 » reste à 0 après ${3:-180} s" >&2; return 1; }
    sleep 3
  done
}

mails() {  # mails <motif1> <motif2> : nombre d'e-mails dont le sujet contient les deux
  curl -s "http://127.0.0.1:8025/api/v1/messages?limit=200" \
    | python3 -c "import json,sys; print(sum('$1' in m['Subject'] and '$2' in m['Subject'] for m in json.load(sys.stdin)['messages']))"
}

# Insère le contenu reçu après la première ligne exactement égale au repère
inserer_apres() {
  EDIT_CONTENT="$(cat)" python3 - "$1" "$2" <<'PY'
import os, sys
path, marker = sys.argv[1:3]
lines = open(path, encoding="utf-8").read().split("\n")
i = lines.index(marker) + 1
lines[i:i] = os.environ["EDIT_CONTENT"].rstrip("\n").split("\n")
open(path, "w", encoding="utf-8").write("\n".join(lines))
PY
}

# Nombre de traces trouvées par une requête TraceQL (dernières 24 h)
traces() {
  curl -sG http://127.0.0.1:3200/api/search --data-urlencode "q=$1" --data-urlencode "start=$(( $(date +%s) - 86400 ))" --data-urlencode "end=$(( $(date +%s) + 60 ))" \
    --data-urlencode "limit=20" 2> /dev/null | python3 -c "import json,sys; print(len(json.load(sys.stdin).get('traces') or []))" 2> /dev/null || echo 0
}
attendre_traces() {  # attendre_traces <requête TraceQL> [secondes]
  local fin=$(( SECONDS + ${2:-120} ))
  until [ "$(traces "$1")" -gt 0 ]; do
    (( SECONDS < fin )) || { echo "tempo : « $1 » ne trouve aucune trace après ${2:-120} s" >&2; return 1; }
    sleep 3
  done
}
