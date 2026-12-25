# Fonctions communes aux scénarios du cours DevSecOps (machine jetable avec Docker).
# Le dossier courant est ~/vigie, le dossier de travail de l'élève.
set -euo pipefail
trap 'echo "échec : ${BASH_SOURCE[0]##*/} ligne $LINENO : $BASH_COMMAND" >&2' ERR
export COSIGN_PASSWORD="banc-d-essai"

# Un bloc de code du cours : block <chapitre/steps/étape.md> <langage> [n]
block() { python3 "$BENCH_REPO/bench/block.py" devsecops "$@"; }
outils() { [ -f outils.sh ] && source ./outils.sh; }
outils || true
