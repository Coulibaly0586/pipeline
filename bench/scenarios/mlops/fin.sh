#!/usr/bin/env bash
# Fin du cours : le plan revérifie tous les chapitres sur l'état final
source "$(dirname "$0")/lib.sh"
curl -sf http://127.0.0.1:8010/sante
