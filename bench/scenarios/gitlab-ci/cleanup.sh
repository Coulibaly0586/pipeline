#!/usr/bin/env bash
# Arrête la stack du cours et supprime ses volumes (seulement ceux du projet Compose de ~/memo-gitlab),
# puis les conteneurs déployés par les pipelines et les images construites sur l'hôte
docker rm -f memo-recette memo-production stats-recette essai-1-0-0 memo-1-0-0 > /dev/null 2>&1 || true
docker compose down -v > /dev/null 2>&1 || true
docker images --format '{{.Repository}}:{{.Tag}}' | grep '^localhost:5050/' | xargs -r docker rmi -f > /dev/null 2>&1 || true
