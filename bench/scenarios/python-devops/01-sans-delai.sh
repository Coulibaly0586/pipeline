#!/usr/bin/env bash
# Contre-test : des requêtes sans timeout (la vérification du délai doit échouer)
source "$(dirname "$0")/lib.sh"
sed -e 's/, timeout=DELAI//' "$S/memoctl.py" > memoctl.py
