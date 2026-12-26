# Fonctions communes aux scénarios du cours Sécurité de Kubernetes (machine jetable, Docker, kind).
# Dossier courant : ~/memo-secu. Le contenu des fichiers vient des blocs du cours.
set -euo pipefail
diagnostic() {
  # Court : le banc n'affiche que les 3000 derniers caractères
  echo "--- diagnostic ---" >&2
  kubectl get pods -A --no-headers 2> /dev/null | grep -v -e " Running " -e " Completed " | head -n 8 >&2 || true
  kubectl get validatingpolicy 2> /dev/null >&2 || true
  kubectl -n memo get events --field-selector type=Warning --no-headers 2> /dev/null | tail -n 5 | cut -c1-300 >&2 || true
}
trap 'diagnostic; echo "échec : ${BASH_SOURCE[0]##*/} ligne $LINENO : $BASH_COMMAND" >&2' ERR
block() { python3 "$BENCH_REPO/bench/block.py" securite-k8s "$@"; }
run_block() { local body; body=$(block "$@"); bash -euo pipefail -c "$body"; }

# Insère le contenu reçu après la première ligne exactement égale au repère
inserer_apres() {
  EDIT_CONTENT="$(cat)" python3 - "$1" "$2" <<'PY'
import os, sys
path, marker = sys.argv[1:3]
lines = open(path, encoding="utf-8").read().split("\n")
i = lines.index(marker)
lines[i + 1:i + 1] = os.environ["EDIT_CONTENT"].rstrip("\n").split("\n")
open(path, "w", encoding="utf-8").write("\n".join(lines))
PY
}

attendre_egal() {  # attendre_egal <valeur> <secondes> <commande…>
  local voulu="$1" fin=$(( SECONDS + $2 )); shift 2
  until [ "$("$@" 2> /dev/null)" = "$voulu" ]; do
    (( SECONDS < fin )) || { echo "« $* » ≠ « $voulu » (obtenu : $("$@" 2>&1 | head -c 300))" >&2; return 1; }
    sleep 3
  done
}

politique_prete() { kubectl get validatingpolicy "$1" -o jsonpath='{.status.conditionStatus.ready}'; }

# Résultats d'une politique dans les PolicyReports du namespace memo : « <total> <échecs> »
rapport() {
  kubectl -n memo get policyreport -o json | python3 -c "import json,sys; r=[x for rep in json.load(sys.stdin)['items'] for x in rep.get('results', []) if x.get('policy', '').endswith('$1')]; print(len(r), sum(x['result'] == 'fail' for x in r))"
}
