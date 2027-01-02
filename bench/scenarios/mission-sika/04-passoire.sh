#!/usr/bin/env bash
# Contre-test : une barrière qui ne refuse jamais rien (le jalon 4 doit échouer)
source "$(dirname "$0")/lib.sh"
sed -i 's/^    if motifs:$/    if False:/' entrainement/promouvoir.py
grep -q '^    if False:$' entrainement/promouvoir.py
