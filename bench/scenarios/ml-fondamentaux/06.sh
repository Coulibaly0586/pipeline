#!/usr/bin/env bash
# Chapitre 6 : expliquer.py, explication.yaml, equite.py (avec le ratio)
source "$(dirname "$0")/lib.sh"
E=06-responsable/steps
block $E/01-expliquer.md python 0 > expliquer.py
cp "$S/explication.yaml" .
solution equite.py $E/02-equite.md python 0
