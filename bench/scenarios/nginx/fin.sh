#!/usr/bin/env bash
# Fin du cours : le plan revérifie tous les chapitres sur l'état final (le groupe vert est actif)
source "$(dirname "$0")/lib.sh"
sleep 5
curl -s http://127.0.0.1:8090/api/sante
