#!/usr/bin/env bash
# Arrête la stack du cours et supprime ses volumes (seulement ceux du projet Compose de ~/memo-sre)
pkill -f "charge.sh" > /dev/null 2>&1 || true
docker compose down -v --rmi local > /dev/null 2>&1 || true
