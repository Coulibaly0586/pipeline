#!/usr/bin/env bash
# Arrête la pile de la mission et supprime ses volumes et ses images
docker compose down -v --remove-orphans 2> /dev/null || true
docker image rm -f sika-outils sika-api 2> /dev/null || true
