# Fonctions communes aux scénarios du cours Git. Dossier courant : ~/memo-git.
# Le contenu des fichiers vient des blocs du cours (bench/block.py), jamais d'une solution en dur.
set -euo pipefail
trap 'echo "échec : ${BASH_SOURCE[0]##*/} ligne $LINENO : $BASH_COMMAND" >&2' ERR
block() { python3 "$BENCH_REPO/bench/block.py" git "$@"; }

# Les consignes « ajoute ceci avant / après telle ligne » : le contenu arrive sur l'entrée standard.
#   insert_before "<ligne repère>" fichier   insère avant la ligne repère
#   insert_def    "<ligne repère>" fichier   idem, suivi de deux lignes vides (une fonction)
#   insert_after  "<ligne repère>" fichier   insère après la ligne repère
#   replace_line  "<ligne repère>" fichier   remplace la ligne repère
# Le repère doit exister tel quel : sinon le cours a changé, et le scénario échoue.
_EDIT_PY='
import os, sys
mode, marker, path, blank = sys.argv[1:5]
content = os.environ["EDIT_CONTENT"].rstrip("\n").split("\n") + [""] * int(blank)
lines = open(path, encoding="utf-8").read().split("\n")
i = lines.index(marker)
if mode == "before":
    lines[i:i] = content
elif mode == "after":
    lines[i + 1:i + 1] = content
else:
    lines[i:i + 1] = content
open(path, "w", encoding="utf-8").write("\n".join(lines))
'
_edit() { EDIT_CONTENT="$(cat)" python3 -c "$_EDIT_PY" "$@"; }
insert_before() { _edit before "$1" "$2" 0; }
insert_def() { _edit before "$1" "$2" 2; }
insert_after() { _edit after "$1" "$2" 0; }
replace_line() { _edit replace "$1" "$2" 0; }
