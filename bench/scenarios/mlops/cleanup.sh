#!/usr/bin/env bash
# Arrête la pile du cours et supprime ses volumes, ses images et le stockage DVC
docker compose down -v --remove-orphans 2> /dev/null || true
docker image rm -f kori-entrainement kori-api kori-orchestrateur 2> /dev/null || true
rm -rf ../kori-stockage
