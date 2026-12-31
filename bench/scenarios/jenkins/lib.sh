# Fonctions communes aux scénarios du cours Jenkins (machine jetable avec Docker). Dossier courant : ~/memo-jenkins.
set -Eeuo pipefail
S="$(cd "$(dirname "${BASH_SOURCE[0]}")/solution" && pwd)"
trap 'echo "échec : ${BASH_SOURCE[0]##*/} ligne $LINENO : $BASH_COMMAND" >&2; docker compose logs --tail 15 jenkins >&2 2> /dev/null || true' ERR
block() { python3 "$BENCH_REPO/bench/block.py" jenkins "$@"; }
J=http://127.0.0.1:8099

admin() { set -a; . ./.env; set +a; echo "admin:$JENKINS_ADMIN_PASSWORD"; }

# Attend que Jenkins réponde à l'API, avec sa configuration chargée (et un job, si on le donne)
attendre_jenkins() {  # attendre_jenkins [job]
  local fin=$(( SECONDS + 300 )) a; a=$(admin)
  until [ "$(curl -s -o /dev/null -w '%{http_code}' -u "$a" "$J/${1:+job/$1/}api/json")" = 200 ]; do
    (( SECONDS < fin )) || { echo "Jenkins ne répond pas${1:+ (job $1)}" >&2; return 1; }
    sleep 5
  done
}

# Attend que l'agent soit connecté
attendre_agent() {
  local fin=$(( SECONDS + 300 )) a; a=$(admin)
  until curl -s -u "$a" "$J/computer/agent-python/api/json?tree=offline" | grep -q '"offline":false'; do
    (( SECONDS < fin )) || { echo "l'agent ne se connecte pas" >&2; return 1; }
    sleep 5
  done
}

pousser() {  # pousser "<message>"
  git -C memo add -A
  git -C memo commit -qm "$1"
  git -C memo push -q git://127.0.0.1:9418/memo.git main
}

# Lance un build et exige le résultat attendu ; sinon, affiche la fin de la console du build
build() {  # build <job> <résultat attendu>
  local a fin r n; a=$(admin); fin=$(( SECONDS + 120 ))
  # Jenkins doit accepter une requête (le crumb répond), pas seulement afficher sa page
  until curl -sf -u "$a" "$J/crumbIssuer/api/json" > /dev/null; do
    (( SECONDS < fin )) || { echo "le crumb ne répond pas" >&2; return 1; }
    sleep 3
  done
  r=$(./outils/lancer.sh "$1" || true)
  if [ "$r" != "$2" ]; then
    n=$(curl -s -u "$a" "$J/job/$1/lastBuild/api/json?tree=number" | python3 -c "import json, sys; print(json.load(sys.stdin)['number'])" 2> /dev/null || echo "?")
    echo "build $1 #$n : « ${r:-rien} » au lieu de $2 ; fin de la console :" >&2
    curl -s -u "$a" "$J/job/$1/lastBuild/consoleText" | tail -n 40 >&2
    return 1
  fi
}
