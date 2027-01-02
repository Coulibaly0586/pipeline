# Fonctions communes aux scénarios du cours Cryptographie appliquée. Dossier courant : ~/crypto-akwaba.
set -Eeuo pipefail
ICI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && (pwd -W 2> /dev/null || pwd))"; S="$ICI/solution"; P="$ICI/projet"   # pwd -W : chemin lisible par le Python de Windows
trap 'echo "échec : ${BASH_SOURCE[0]##*/} ligne $LINENO : $BASH_COMMAND" >&2' ERR
block() { python3 "$BENCH_REPO/bench/block.py" cyber-cryptographie "$@"; }
run_block() { local body; body=$(block "$@"); bash -euo pipefail -c "$body"; }

# solution <fichier> <bloc…> : copie la solution, après avoir vérifié qu'elle prolonge le bloc du cours
solution() {
  block "${@:2}" | python3 -c "
import sys
lignes = open(sys.argv[1], encoding='utf-8').read().splitlines()
absentes = [l for l in sys.stdin.buffer.read().decode().splitlines() if l.strip() and '# à toi' not in l and l not in lignes]
sys.exit('le bloc de ' + sys.argv[1] + ' a des lignes absentes : ' + repr(absentes[:3]) if absentes else 0)" "$S/$1"
  cp "$S/$1" "$1"
}
