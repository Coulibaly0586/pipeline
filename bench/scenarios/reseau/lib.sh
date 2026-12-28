# Fonctions communes aux scénarios du cours Réseau (machine jetable avec Docker).
# Dossier courant : ~/memo-reseau. Le contenu des fichiers vient des blocs du cours.
set -euo pipefail
diagnostic() {
  # Court : le banc n'affiche que la fin de la sortie
  echo "--- diagnostic ---" >&2
  docker compose ps --format '{{.Service}} {{.Status}}' >&2 2> /dev/null || true
  for s in proxy dns; do echo "[$s]" >&2; docker compose logs --tail 5 --no-log-prefix $s 2>&1 | cut -c1-250 >&2; done
}
trap 'diagnostic; echo "échec : ${BASH_SOURCE[0]##*/} ligne $LINENO : $BASH_COMMAND" >&2' ERR
block() { python3 "$BENCH_REPO/bench/block.py" reseau "$@"; }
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

# attendre_cmd <secondes> <commande…> : jusqu'à ce que la commande réussisse
attendre_cmd() {
  local fin=$(( SECONDS + $1 )); shift
  until "$@" > /dev/null 2>&1; do
    (( SECONDS < fin )) || { echo "« $* » échoue toujours" >&2; "$@" >&2 || true; return 1; }
    sleep 2
  done
}
etat_sante() { docker inspect -f '{{.State.Health.Status}}' "$(docker compose ps -q "$1")"; }
sain() { [ "$(etat_sante "$1")" = healthy ]; }
malade() { [ "$(etat_sante "$1")" = unhealthy ]; }
resout() { docker compose exec -T outils dig +short "$1" | grep -qx "$2"; }

# Augmente le numéro de série de la zone memo.lab (après une modification)
serie_plus_un() {
  python3 - <<'PY'
import re
p = "dns/memo.lab.zone"
s = open(p, encoding="utf-8").read()
s = re.sub(r"(admin\.memo\.lab\. )(\d+)", lambda m: m.group(1) + str(int(m.group(2)) + 1), s)
open(p, "w", encoding="utf-8").write(s)
PY
}

# Charge un fichier de règles nftables dans l'espace réseau d'un service
nft_charger() {  # nft_charger <service> <fichier>
  docker run --rm -i --network container:"$(docker compose ps -q "$1")" --cap-add NET_ADMIN \
    nicolaka/netshoot:v0.17 nft -f - < "$2"
}
