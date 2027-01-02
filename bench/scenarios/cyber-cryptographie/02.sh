#!/usr/bin/env bash
# Chapitre 2 : AES-GCM, puis les défauts d'ECB et de CTR
source "$(dirname "$0")/lib.sh"
E=02-symetrique/steps
solution coffre.py $E/01-coffre.md python 0
run_block $E/01-coffre.md bash 1
run_block $E/02-modes.md bash 0
differents() { od -An -v -tx1 -w16 "$1" | sort -u | wc -l | xargs; }
printf 'ecb: %s\nctr: %s\n' "$(differents symetrique/gardes.ecb)" "$(differents symetrique/gardes.ctr)" > symetrique/constat.txt
run_block $E/02-modes.md bash 1
solution falsifier.py $E/02-modes.md python 0
run_block $E/02-modes.md bash 2
