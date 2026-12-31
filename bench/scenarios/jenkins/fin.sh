#!/usr/bin/env bash
# Fin du cours : le plan revérifie ce qui doit tenir sur l'état final (après la reconstruction)
source "$(dirname "$0")/lib.sh"
docker compose ps
