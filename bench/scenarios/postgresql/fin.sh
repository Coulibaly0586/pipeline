#!/usr/bin/env bash
# Fin du cours : le plan revérifie tous les chapitres sur l'état final
source "$(dirname "$0")/lib.sh"
docker compose --profile restauration ps
