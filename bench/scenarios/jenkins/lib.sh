# Fonctions communes aux scénarios du cours Jenkins (machine jetable avec Docker). Dossier courant : ~/memo-jenkins.
set -Eeuo pipefail
S="$(cd "$(dirname "${BASH_SOURCE[0]}")/solution" && pwd)"
trap 'echo "échec : ${BASH_SOURCE[0]##*/} ligne $LINENO : $BASH_COMMAND" >&2; docker compose logs --tail 3 jenkins >&2 2> /dev/null || true' ERR
block() { python3 "$BENCH_REPO/bench/block.py" jenkins "$@"; }
J=http://127.0.0.1:8099

admin() { set -a; . ./.env; set +a; echo "admin:$JENKINS_ADMIN_PASSWORD"; }

# Attend que Jenkins réponde à l'API, avec sa configuration chargée (et un job, si on le donne)
attendre_jenkins() {  # attendre_jenkins [job]
  local fin=$(( SECONDS + 300 )) a; a=$(admin)
  until [ "$(curl -s -o /dev/null -w '%{http_code}' -u "$a" "$J/${1:+job/$1/}api/json")" = 200 ]; do
    if (( SECONDS >= fin )); then
      echo "--- code HTTP : $(curl -s -o /dev/null -w '%{http_code}' -u "$a" "$J/${1:+job/$1/}api/json") ; jobs : $(curl -s -u "$a" "$J/api/json?tree=jobs%5Bname%5D" | head -c 300)" >&2
      echo "--- casc.yaml vu par le conteneur : $(docker compose exec -T jenkins grep -c "pipelineJob(" /var/jenkins_home/casc.yaml) job(s) ; sur l'hôte : $(grep -c "pipelineJob(" casc.yaml) ; jobs sur disque : $(docker compose exec -T jenkins ls /var/jenkins_home/jobs | tr '
' ' ')" >&2
      docker compose logs --since 10m jenkins 2>&1 | grep -iE 'memo-nuit|job-dsl|javaposse' | cut -c 1-170 | tail -n 4 >&2
      docker compose logs --since 10m jenkins 2>&1 | grep -E 'SEVERE|WARNING|Exception|Caused by|ERROR|onReady|Started initialization|casc' | grep -v 'duplicates one seen' | cut -c 1-170 | tail -n 14 >&2
      echo "Jenkins ne répond pas${1:+ (job $1)}" >&2; return 1
    fi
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
  git -C memo diff --cached --quiet || git -C memo commit -qm "$1"     # rien à commiter : on pousse tel quel
  git -C memo push -q git://127.0.0.1:9418/memo.git main
}

# Lance un build et exige le résultat attendu. Jenkins qui vient de redémarrer peut refuser
# le lancement : on réessaie alors. En cas d'échec, le message utile s'affiche en DERNIER
# (le banc ne garde que la fin de la sortie).
build() {  # build <job> <résultat attendu>
  local a r n essai err; a=$(admin); err=$(mktemp)
  for essai in 1 2 3; do
    until curl -sf -u "$a" "$J/crumbIssuer/api/json" > /dev/null; do sleep 3; done
    r=$(./outils/lancer.sh "$1" 2> "$err" || true)
    [ "$r" = "$2" ] && { rm -f "$err"; return 0; }
    grep -q "lancé" "$err" && break          # le build a tourné : réessayer ne servirait à rien
    sleep 10
  done
  n=$(curl -s -u "$a" "$J/job/$1/lastBuild/api/json?tree=number" | python3 -c "import json, sys; print(json.load(sys.stdin)['number'])" 2> /dev/null || echo "aucun")
  [ "$n" != aucun ] && curl -s -u "$a" "$J/job/$1/lastBuild/consoleText" | tail -n 30 >&2
  echo "--- lancer.sh (essai $essai) :" >&2; cat "$err" >&2
  echo "build $1 : « ${r:-rien} » au lieu de $2 (dernier build : $n)" >&2
  rm -f "$err"; return 1
}
