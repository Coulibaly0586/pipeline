#!/usr/bin/env bash
# Contre-test du projet final : un échange signé et chiffré, mais sans contrôle du numéro (à refuser)
source "$(dirname "$0")/lib.sh"
run_block 08-projet-final/steps/02-echange.md bash 0
mkdir -p echange
sed 's/if entete\["numero"\] <= dernier:/if False:/' "$P/echange.py" > echange.py
grep -q 'if False:' echange.py
