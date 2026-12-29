#!/usr/bin/env bash
# Retire ce que la mission a créé : le projet Compose de ~/lumio, ses volumes et ses images (seulement ça)
docker rm -f memo-essai > /dev/null 2>&1 || true
docker compose down -v > /dev/null 2>&1 || true
docker image rm lumio-memo:2.1.0 lumio-memo:2.2.0 > /dev/null 2>&1 || true
