#!/usr/bin/env bash
# Chapitre 3 : le mauvais commit est annulé par un revert
source "$(dirname "$0")/lib.sh"
git revert HEAD --no-edit > /dev/null
grep -q 'CARNET = Path("notes.txt")' memo.py
git reflog > /dev/null
