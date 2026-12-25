# Fonctions communes aux scénarios du cours Kubernetes (machine jetable avec Docker).
# Le dossier courant est ~/memo-k8s, le dossier de travail de l'élève.
set -euo pipefail
# En cas d'échec : l'état du namespace memo, pour comprendre sans rejouer
diagnostic() {
  {
    kubectl -n memo get pods -o wide
    kubectl -n memo describe pods | grep -A25 '^Events:' | tail -40
    kubectl -n memo logs -l app=memo --tail=15 --all-containers --prefix
  } >&2 2>&1 || true
}
trap 'echo "échec : ${BASH_SOURCE[0]##*/} ligne $LINENO : $BASH_COMMAND" >&2; diagnostic' ERR
block() { python3 "$BENCH_REPO/bench/block.py" kubernetes-cka "$@"; }
# Exécute un bloc bash du cours dans un bash normal (comme le terminal d'un élève)
run_block() { local body; body=$(block "$@"); bash -c "$body"; }
NS="kubectl -n memo"
attendre_memo() {
  for _ in $(seq 1 60); do
    curl -sf -H 'Host: memo.localhost' http://127.0.0.1:8088/sante > /dev/null && return 0
    sleep 3
  done
  echo "Mémo ne répond pas par la Gateway" >&2; return 1
}
