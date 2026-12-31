#!/usr/bin/env bash
# Contre-test : memo_lecture reçoit le droit d'écrire (un rôle « lecture » trop généreux)
source "$(dirname "$0")/lib.sh"
q "GRANT INSERT ON notes TO memo_lecture" > /dev/null
