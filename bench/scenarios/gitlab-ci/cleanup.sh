#!/usr/bin/env bash
# Arrête la stack du cours et supprime ses volumes (seulement ceux du projet Compose de ~/memo-gitlab)
docker compose down -v > /dev/null 2>&1 || true
