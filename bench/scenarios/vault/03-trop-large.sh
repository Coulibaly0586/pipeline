#!/usr/bin/env bash
# Contre-test : une politique qui permet aussi d'écrire doit être refusée
source "$(dirname "$0")/lib.sh"
sed 's/\["read"\]/["read", "update"]/' politiques/memo.hcl | ./vault policy write memo -
