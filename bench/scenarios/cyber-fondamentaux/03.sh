#!/usr/bin/env bash
# Chapitre 3 : les courriels, les tactiques ATT&CK et la règle de détection
source "$(dirname "$0")/lib.sh"
cp "$S/courriels.csv" "$S/attaque.csv" analyse/ && cp "$S/detecter.sh" .
