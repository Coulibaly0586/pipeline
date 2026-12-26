#!/usr/bin/env bash
# Chapitre 6 : le fixup fondu par rebase --autosquash, puis la livraison en avance rapide
source "$(dirname "$0")/lib.sh"
git reset -q --hard ORIG_HEAD               # main revient avant la livraison ratée
git switch -q export
GIT_SEQUENCE_EDITOR=: git rebase -q -i --autosquash main
if grep -q "^fixup!" <<< "$(git log --format=%s main..export)"; then echo "fixup non fondu" >&2; exit 1; fi
git switch -q main
out=$(git merge export); grep -q "Fast-forward" <<< "$out"
