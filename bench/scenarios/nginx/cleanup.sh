#!/usr/bin/env bash
# Retire le projet Compose du cours (conteneurs, volume, images de Mémo), et seulement lui
docker compose down -v > /dev/null 2>&1 || true
docker image rm memo-nginx:2.0.0 memo-nginx:2.1.0 > /dev/null 2>&1 || true
