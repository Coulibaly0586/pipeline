# Fonctions communes aux scénarios du cours SRE (machine jetable avec Docker).
# Dossier courant : ~/memo-sre. Le contenu des fichiers vient des blocs du cours.
set -Eeuo pipefail    # -E : le piège ERR vaut aussi dans les fonctions (diagnostic)
diagnostic() {
  # Court : le banc n'affiche que la fin de la sortie
  echo "--- diagnostic ---" >&2
  docker compose ps --format '{{.Service}} {{.Status}}' >&2 2> /dev/null || true
  curl -s http://127.0.0.1:9093/api/v2/alerts 2> /dev/null | python3 -c "import json, sys; [print(a['labels']['alertname'], a['status']['state'], file=sys.stderr) for a in json.load(sys.stdin)]" 2> /dev/null || true
  tail -n 5 bipeur/notifications.jsonl 2> /dev/null | cut -c1-160 >&2 || true
}
trap 'diagnostic; echo "échec : ${BASH_SOURCE[0]##*/} ligne $LINENO : $BASH_COMMAND" >&2' ERR
block() { python3 "$BENCH_REPO/bench/block.py" sre "$@"; }
# Les blocs du cours tapent « docker compose exec » pour un terminal : le banc n'en a pas (-T)
run_block() {
  local body
  body=$(block "$@" | sed -E 's/docker compose exec (-T )?/docker compose exec -T /g')
  bash -euo pipefail -c "$body"
}

# Insère le contenu reçu avant (ou après) la première ligne exactement égale au repère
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
ajouter() { { printf '\n'; cat; } >> "$1"; }

# attendre_cmd <secondes> <commande…> : jusqu'à ce que la commande réussisse
attendre_cmd() {
  local fin=$(( SECONDS + $1 )); shift
  until "$@" > /dev/null 2>&1; do
    (( SECONDS < fin )) || { echo "« $* » échoue toujours" >&2; return 1; }
    sleep 3
  done
}

# Les notifications du bipeur : combien pour <alerte> <statut> ? Et attendre qu'il en arrive une nouvelle
compte_notif() {
  python3 -c "import json, sys; print(sum(1 for l in open('bipeur/notifications.jsonl') if (x := json.loads(l))['alerte'] == sys.argv[1] and x['statut'] == sys.argv[2]))" "$1" "$2" 2> /dev/null || echo 0
}
plus_de_notif() { [ "$(compte_notif "$1" "$2")" -gt "$3" ]; }
attendre_notif() {  # attendre_notif <alerte> <statut> <compte avant> [secondes] [port à charger]
  local fin=$(( SECONDS + ${4:-180} ))
  until plus_de_notif "$1" "$2" "$3"; do
    (( SECONDS < fin )) || { echo "aucune nouvelle notification $1 $2" >&2; return 1; }
    for _ in $(seq 1 15); do curl -s -o /dev/null "http://127.0.0.1:${5:-8080}/notes" & sleep 0.2; done; wait
  done
}

etat_alerte() {  # etat_alerte <alerte> : son état dans Alertmanager (active, suppressed…)
  curl -s http://127.0.0.1:9093/api/v2/alerts | python3 -c "import json, sys; print(' '.join(a['status']['state'] for a in json.load(sys.stdin) if a['labels']['alertname'] == sys.argv[1]))" "$1"
}
alerte_dans_etat() { [ "$(etat_alerte "$1")" = "$2" ]; }
alerte_absente() { [ -z "$(etat_alerte "$1")" ]; }      # résolue : Alertmanager ne la montre plus
