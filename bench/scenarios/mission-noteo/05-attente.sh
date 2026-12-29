#!/usr/bin/env bash
# Contre-test : les notes sont migrées, mais l'urgence n'est pas traitée (toujours la 2.0.0, aucune mesure)
source "$(dirname "$0")/lib.sh"
curl -s http://127.0.0.1:8095/sante
