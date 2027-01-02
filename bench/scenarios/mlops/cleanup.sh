#!/usr/bin/env bash
# Arrête la pile du cours et supprime ses volumes et ses images
docker compose down -v --remove-orphans 2> /dev/null || true
docker image rm -f kori-entrainement kori-api 2> /dev/null || true
