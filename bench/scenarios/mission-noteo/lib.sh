# Fonctions communes aux scénarios de la mise en situation Notéo (machine jetable avec Docker et kind).
# Dossier courant : ~/noteo. La solution de référence est dans solution/ ; le reste vient des blocs.
set -Eeuo pipefail    # -E : le piège ERR vaut aussi dans les fonctions (diagnostic)
S="$(cd "$(dirname "${BASH_SOURCE[0]}")/solution" && pwd)"
K=(--context kind-noteo)
diagnostic() {
  # Court et dans cet ordre : le banc n'affiche que les 3000 derniers caractères
  echo "--- diagnostic ---" >&2
  kubectl "${K[@]}" get pods -A --no-headers 2> /dev/null | grep -v -e " Running " -e " Completed " | head -n 8 >&2 || true
  kubectl "${K[@]}" -n argocd get application memo -o jsonpath="{.metadata.name}: sync={.status.sync.status} santé={.status.health.status} {.status.operationState.message} conditions={.status.conditions}" 2> /dev/null | cut -c1-600 >&2 || true
  echo >&2
  kubectl "${K[@]}" -n noteo get events --field-selector type=Warning --no-headers 2> /dev/null | tail -n 4 | cut -c1-250 >&2 || true
}
trap 'diagnostic; echo "échec : ${BASH_SOURCE[0]##*/} ligne $LINENO : $BASH_COMMAND" >&2' ERR
block() { python3 "$BENCH_REPO/bench/block.py" mission-noteo "$@"; }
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

attendre_egal() {  # attendre_egal <valeur> <secondes> <commande…>
  local voulu="$1" fin=$(( SECONDS + $2 )); shift 2
  until [ "$("$@" 2> /dev/null)" = "$voulu" ]; do
    (( SECONDS < fin )) || { echo "« $* » ≠ « $voulu » (obtenu : $("$@" 2>&1 | head -c 300))" >&2; return 1; }
    sleep 3
  done
}

etat_app() { kubectl "${K[@]}" -n argocd get application memo -o jsonpath='{.status.sync.status} {.status.health.status}'; }
revision_app() { kubectl "${K[@]}" -n argocd get application memo -o jsonpath='{.status.sync.revision}'; }

# Après un git push : Argo CD relit le dépôt, déploie le dernier commit, et l'Application est saine
deployer() {
  kubectl "${K[@]}" -n argocd annotate application memo argocd.argoproj.io/refresh=normal --overwrite > /dev/null
  attendre_egal "$(git -C depot rev-parse HEAD)" 300 revision_app
  attendre_egal "Synced Healthy" 300 etat_app
  kubectl "${K[@]}" -n noteo rollout status deployment/memo --timeout=3m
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
