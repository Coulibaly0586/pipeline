#!/usr/bin/env bash
# Chapitre 5 : la fusion refaite proprement, puis une fusion abandonnée
source "$(dirname "$0")/lib.sh"
git reset -q --hard HEAD~1                  # retour avant la mauvaise fusion (premier parent : main)
! git merge tri > /dev/null 2>&1
# Résolution : le bloc entre les marqueurs remplacé par la ligne du cours
resolved="$(block 05-conflits/steps/02-resoudre.md python 0)" python3 - <<'PY'
import os, re
text = open("memo.py", encoding="utf-8").read()
# $(…) a retiré le saut de ligne final du bloc : on le remet
text = re.sub(r"<<<<<<< .*?\n.*?>>>>>>> [^\n]*\n", lambda _: os.environ["resolved"] + "\n", text, flags=re.S)
open("memo.py", "w", encoding="utf-8").write(text)
PY
if grep -qE '^(<<<<<<<|=======|>>>>>>>)' memo.py; then echo "marqueurs restants" >&2; exit 1; fi
python3 -B memo.py > /dev/null
git add memo.py
git commit -q --no-edit

eval "$(block 05-conflits/steps/03-abandonner.md bash 0 | grep -v '^git merge conflit')"
! git merge conflit > /dev/null 2>&1
git merge --abort
git revert HEAD --no-edit > /dev/null
grep -q 'CARNET = Path("notes.txt")' memo.py
