#!/usr/bin/env bash
# Retire le projet Compose du cours (conteneurs et volumes), et seulement lui
docker compose --profile restauration down -v > /dev/null 2>&1 || true
