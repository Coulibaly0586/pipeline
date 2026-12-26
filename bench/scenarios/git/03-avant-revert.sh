#!/usr/bin/env bash
# Chapitre 3, avant le revert : restore, amend, puis le mauvais commit (contre-test du revert)
source "$(dirname "$0")/lib.sh"
echo "print('oups')" >> memo.py
git restore memo.py
echo "print('oups')" >> memo.py
git add memo.py
git restore --staged memo.py
git restore memo.py
git diff --quiet HEAD

step=03-annuler/steps/02-amend.md
block $step python 0 | insert_def 'if __name__ == "__main__":' memo.py
block $step python 1 | insert_before '    elif len(sys.argv) == 3 and sys.argv[1] == "supprimer":' memo.py
python3 memo.py aide | grep -q "Utilisation"
git add memo.py
git commit -qm "Ajouter la commande aide"
block $step markdown 0 >> README.md
git add README.md
git commit -q --amend --no-edit

sed -i 's|CARNET = Path("notes.txt")|CARNET = Path("/tmp/notes.txt")|' memo.py
git commit -qam "Ranger le carnet dans /tmp"
