#!/usr/bin/env bash
# Contre-test : la politique existe, mais ni rôle AppRole, ni rôle database, ni clé : l'étape 2 doit être refusée
source "$(dirname "$0")/lib.sh"
./vault policy read paie > /dev/null
