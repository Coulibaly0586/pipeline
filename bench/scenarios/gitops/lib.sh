# Fonctions communes aux scénarios du cours GitOps (machine jetable avec Docker et kind).
# Dossier courant : ~/memo-gitops. Le contenu des fichiers vient des blocs du cours.
set -euo pipefail
diagnostic() {
  # Court et dans cet ordre : le banc n'affiche que les 3000 derniers caractères
  echo "--- diagnostic ---" >&2
  kubectl get pods -A --no-headers 2> /dev/null | grep -v -e " Running " -e " Completed " | head -n 8 >&2 || true
  for app in memo-staging memo-prod; do
    kubectl -n argocd get application "$app" -o jsonpath="{.metadata.name}: sync={.status.sync.status} santé={.status.health.status} opération={.status.operationState.phase} {.status.operationState.message} conditions={.status.conditions}" 2> /dev/null | cut -c1-700 >&2 || true
    echo >&2
  done
}
# La ligne d'échec en dernier : le banc n'affiche que la fin de la sortie
trap 'diagnostic; echo "échec : ${BASH_SOURCE[0]##*/} ligne $LINENO : $BASH_COMMAND" >&2' ERR
block() { python3 "$BENCH_REPO/bench/block.py" gitops "$@"; }
run_block() { local body; body=$(block "$@"); bash -euo pipefail -c "$body"; }
git config --global user.name > /dev/null 2>&1 || git config --global user.name "Banc d'essai"
git config --global user.email > /dev/null 2>&1 || git config --global user.email "banc@example.org"

attendre() {  # attendre <url> <motif> [secondes]
  local fin=$(( SECONDS + ${3:-180} ))
  until out=$(curl -sf "$1" 2> /dev/null) && grep -q -- "$2" <<< "$out"; do
    (( SECONDS < fin )) || { echo "$1 : « $2 » absent après ${3:-180} s" >&2; return 1; }
    sleep 3
  done
}

# Attend qu'une commande affiche exactement la valeur voulue
attendre_egal() {  # attendre_egal <valeur> <secondes> <commande…>
  local voulu="$1" fin=$(( SECONDS + $2 )); shift 2
  until [ "$("$@" 2> /dev/null)" = "$voulu" ]; do
    (( SECONDS < fin )) || { echo "« $* » ≠ « $voulu » (obtenu : $("$@" 2>&1 | head -c 300))" >&2; return 1; }
    sleep 3
  done
}

etat_app() { kubectl -n argocd get application "$1" -o jsonpath='{.status.sync.status} {.status.health.status}'; }
revision_app() { kubectl -n argocd get application "$1" -o jsonpath='{.status.sync.revision}'; }
relire() { kubectl -n argocd annotate application "$1" argocd.argoproj.io/refresh=normal --overwrite > /dev/null; }

# Après un git push : Argo CD relit le dépôt, déploie le dernier commit, et l'Application est saine
deployer() {  # deployer <application>
  relire "$1"
  attendre_egal "$(git rev-parse HEAD)" 300 revision_app "$1"
  attendre_egal "Synced Healthy" 300 etat_app "$1"
}

# Les dépôts Git distants mettent un instant à accepter SSH après le démarrage du conteneur
attendre_depot() {
  local fin=$(( SECONDS + 60 ))
  until git ls-remote origin > /dev/null 2>&1; do
    (( SECONDS < fin )) || { echo "le serveur Git ne répond pas" >&2; return 1; }
    sleep 2
  done
}
