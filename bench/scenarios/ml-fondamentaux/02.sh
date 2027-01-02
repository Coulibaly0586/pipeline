#!/usr/bin/env bash
# Chapitre 2 : explorer.py, puis graphiques.py
source "$(dirname "$0")/lib.sh"
E=02-explorer/steps
solution explorer.py $E/01-premier-regard.md python 0
solution graphiques.py $E/02-graphiques.md python 0
./py graphiques.py > /dev/null
