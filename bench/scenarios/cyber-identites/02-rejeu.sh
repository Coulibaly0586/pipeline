#!/usr/bin/env bash
# Contre-test : un code peut servir deux fois (l'étape doit être refusée)
source "$(dirname "$0")/lib.sh"
sed 's/if pas <= dernier_pas:/if False:/' "$S/totp.py" > totp.py
grep -q 'if False:' totp.py
