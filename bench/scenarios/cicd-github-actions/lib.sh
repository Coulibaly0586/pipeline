# Fonctions communes aux scénarios du cours CI/CD : seules les étapes LOCALES sont rejouées
# (les étapes « sur GitHub » demandent un vrai dépôt de l'élève). Dossier courant : ~/memo-ci.
set -euo pipefail
trap 'echo "échec : ${BASH_SOURCE[0]##*/} ligne $LINENO : $BASH_COMMAND" >&2' ERR
block() { python3 "$BENCH_REPO/bench/block.py" cicd-github-actions "$@"; }
