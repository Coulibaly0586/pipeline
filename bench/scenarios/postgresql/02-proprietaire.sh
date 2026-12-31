#!/usr/bin/env bash
# Contre-test : memo_app propriétaire de la table (il peut alors la supprimer)
source "$(dirname "$0")/lib.sh"
q "ALTER TABLE notes OWNER TO memo_app" > /dev/null
