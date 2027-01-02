# Fonctions communes aux scénarios du cours ML sur Kubernetes (machine jetable avec Docker et kind).
# Dossier courant : ~/kori-k8s. Le contenu des fichiers vient des blocs du cours.
set -Eeuo pipefail
ICI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; S="$ICI/solution"; P="$ICI/projet"
K=(kubectl --context kind-kori -n kori)
diagnostic() {
  echo "--- diagnostic ---" >&2
  kubectl --context kind-kori get pods -A --no-headers 2> /dev/null | grep -v -e " Running " -e " Completed " | head -n 8 >&2 || true
  "${K[@]}" get rollout kori-api -o jsonpath='rollout : {.status.phase} {.status.message}' 2> /dev/null | cut -c1-500 >&2 || true
  "${K[@]}" get analysisrun -o jsonpath='{range .items[*]}{.metadata.name} {.status.phase} {.status.metricResults[*].measurements[*].value}{"\n"}{end}' 2> /dev/null | tail -n 4 >&2 || true
  kubectl --context kind-kori -n argocd get application kori -o jsonpath='application : {.status.sync.status} {.status.health.status} {.status.conditions}' 2> /dev/null | cut -c1-500 >&2 || true
  echo >&2
}
trap 'diagnostic; echo "échec : ${BASH_SOURCE[0]##*/} ligne $LINENO : $BASH_COMMAND" >&2' ERR
block() { python3 "$BENCH_REPO/bench/block.py" ml-kubernetes "$@"; }
run_block() { local body; body=$(block "$@"); bash -euo pipefail -c "$body"; }
git config --global user.name > /dev/null 2>&1 || git config --global user.name "Banc d'essai"
git config --global user.email > /dev/null 2>&1 || git config --global user.email "banc@example.org"

# Les images publiques, tirées d'avance par le nœud, avec des essais : un registre lent ne fait plus échouer le banc
tirer() {
  local image essai
  for image in "$@"; do
    for essai in 1 2 3 4 5; do
      docker exec kori-control-plane crictl pull "$image" > /dev/null && break
      [ "$essai" = 5 ] && { echo "impossible de tirer $image" >&2; return 1; }
      sleep $((essai * 10))
    done
  done
}

entrainer() {  # entrainer <arguments de entrainer.py, séparés par des virgules>
  local job
  job=$(sed "s#--donnees, donnees/prets.csv\]#$1]#" entrainement/job.yaml | kubectl create -f - -o name)
  "${K[@]}" wait --for=condition=complete "$job" --timeout=5m > /dev/null
  "${K[@]}" logs "$job" | tail -n 1
}

version() { sed -i "s/KORI_MODELE_VERSION, value: \"[0-9]*\"/KORI_MODELE_VERSION, value: \"$1\"/" k8s/api.yaml; }

servie() { curl -s http://127.0.0.1:8030/pret | python3 -c "import json, sys; print(json.load(sys.stdin)['version'])" 2> /dev/null || true; }

# Attend que le Rollout ait traité la version demandée, et soit dans la phase voulue
phase() {  # phase <Healthy|Degraded> <version demandée> [secondes]
  local fin=$(( SECONDS + ${3:-420} )) vue
  until vue=$("${K[@]}" get rollout kori-api -o json | python3 -c "
import json, subprocess, sys
r = json.load(sys.stdin); s = r['status']
rs = json.loads(subprocess.run(['kubectl', '--context', 'kind-kori', '-n', 'kori', 'get', 'rs', '-l', 'rollouts-pod-template-hash=' + s.get('currentPodHash', '?'), '-o', 'json'], capture_output=True, text=True).stdout)['items']
print(s.get('phase'), rs[0]['spec']['template']['spec']['containers'][0]['env'][0]['value'] if rs else '?')"); [ "$vue" = "$1 $2" ]; do
    (( SECONDS < fin )) || { echo "Rollout : « $vue » au lieu de « $1 $2 »" >&2; return 1; }
    sleep 4
  done
  [ "$1" = Degraded ] || seule "$2"
}

# Un canari refusé garde son pod une trentaine de secondes, et répond encore à quelques clients :
# attendre qu'il ne reste que des pods de la version voulue
seule() {
  local fin=$(( SECONDS + 180 )) autres
  until autres=$("${K[@]}" get pods -l app=kori-api -o json | python3 -c "
import json, sys
v = [next(e['value'] for e in p['spec']['containers'][0]['env'] if e['name'] == 'KORI_MODELE_VERSION') for p in json.load(sys.stdin)['items'] if 'deletionTimestamp' not in p['metadata']]
print(len([x for x in v if x != sys.argv[1]]) if v else 'aucun pod')" "$1"); [ "$autres" = 0 ]; do
    (( SECONDS < fin )) || { echo "des pods d'une autre version que la $1 restent : $autres" >&2; return 1; }
    sleep 3
  done
}

# Après un git push : Argo CD relit le dépôt et applique le dernier commit
synchroniser() {
  local fin=$(( SECONDS + 240 )) voulu; voulu=$(git rev-parse HEAD)
  kubectl --context kind-kori -n argocd annotate application kori argocd.argoproj.io/refresh=normal --overwrite > /dev/null
  until [ "$(kubectl --context kind-kori -n argocd get application kori -o jsonpath='{.status.sync.status} {.status.sync.revision}')" = "Synced $voulu" ]; do
    (( SECONDS < fin )) || { echo "l'Application n'a pas appliqué $voulu" >&2; return 1; }
    sleep 3
  done
}

application_saine() {
  kubectl --context kind-kori -n argocd wait --for=jsonpath='{.status.health.status}'=Healthy application/kori --timeout=5m > /dev/null
}
