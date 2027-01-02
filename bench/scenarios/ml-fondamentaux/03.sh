#!/usr/bin/env bash
# Chapitre 3 : nettoyer.py (avec le retrait de la fuite), fuite.py
source "$(dirname "$0")/lib.sh"
E=03-preparer/steps
solution nettoyer.py $E/01-nettoyer.md python 0
block $E/02-fuite.md python 0 > fuite.py
./py nettoyer.py > /dev/null
