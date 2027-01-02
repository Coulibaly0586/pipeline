# Fonctions communes aux scénarios du cours Fondamentaux du ML. Dossier courant : ~/ml-bases.
set -Eeuo pipefail
S="$(cd "$(dirname "${BASH_SOURCE[0]}")/solution" && (pwd -W 2> /dev/null || pwd))"   # pwd -W : chemin lisible par le Python de Windows
P="$(cd "$(dirname "${BASH_SOURCE[0]}")/projet" && (pwd -W 2> /dev/null || pwd))"
trap 'echo "échec : ${BASH_SOURCE[0]##*/} ligne $LINENO : $BASH_COMMAND" >&2' ERR

block() { python3 "$BENCH_REPO/bench/block.py" ml-fondamentaux "$@"; }

# contient <fichier> <bloc…> : chaque ligne du bloc du cours (sauf les commentaires et les « à toi ») figure dans la solution du banc
contient() {
  local fichier=$1; shift
  block "$@" | python3 -c "
import sys
lignes = open(sys.argv[1], encoding='utf-8').read().splitlines()
absentes = [l for l in sys.stdin.read().splitlines() if l.strip() and not l.strip().startswith('#') and 'à toi' not in l and l not in lignes]
sys.exit('le bloc ' + ' '.join(sys.argv[2:]) + ' a des lignes absentes de ' + sys.argv[1] + ' : ' + repr(absentes[:3]) if absentes else 0)" "$fichier" "$@"
}

# solution <fichier> <bloc…> : copie la solution du banc, après avoir vérifié qu'elle prolonge le bloc du cours
solution() { contient "$S/$1" "${@:2}"; cp "$S/$1" "$1"; }
