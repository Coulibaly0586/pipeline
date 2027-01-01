#!/usr/bin/env bash
# Retire le projet Compose du cours (conteneurs, volumes, images construites), et seulement lui
docker compose down -v --rmi local > /dev/null 2>&1 || true
