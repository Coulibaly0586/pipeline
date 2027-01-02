#!/usr/bin/env bash
# Chapitre 2 : les codes TOTP, puis leur relais
source "$(dirname "$0")/lib.sh"
E=02-mfa/steps
solution totp.py $E/01-totp.md python 0
run_block $E/01-totp.md bash 0
run_block $E/02-relais.md bash 0
cp "$S/methodes.csv" "$S/reflexes.md" mfa/
