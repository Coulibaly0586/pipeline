# Fonctions communes aux scénarios du cours Terraform (machine jetable avec Docker).
# Le dossier courant est ~/memo-infra, le dossier de travail de l'élève.
set -euo pipefail
trap 'echo "échec : ${BASH_SOURCE[0]##*/} ligne $LINENO : $BASH_COMMAND" >&2' ERR
block() { python3 "$BENCH_REPO/bench/block.py" terraform-iac "$@"; }
run_block() { local body; body=$(block "$@"); bash -c "$body"; }
export TF_IN_AUTOMATION=1
attendre() {
  for _ in $(seq 1 30); do curl -sf "$1" > /dev/null && return 0; sleep 2; done
  echo "$1 ne répond pas" >&2; return 1
}
