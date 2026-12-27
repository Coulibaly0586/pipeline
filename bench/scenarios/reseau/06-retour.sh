#!/usr/bin/env bash
# Retour aux règles du cours : Mémo redevient sain
source "$(dirname "$0")/lib.sh"
./pare-feu/appliquer.sh memo
attendre_cmd 90 sain memo
