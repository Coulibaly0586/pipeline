#!/usr/bin/env bash
# Projet final, partie 3 : la stack memo, tirée du registre, derrière le Traefik de Nourri
source "$(dirname "$0")/lib.sh"
docker image rm registry.nourri.local:5000/memo:1.0.0 > /dev/null   # elle doit venir du registre
docker compose -f ~/nourri/memo/compose.yaml up -d --wait --wait-timeout 120
docker image inspect registry.nourri.local:5000/memo:1.0.0 --format '{{.RepoDigests}}'
for _ in $(seq 1 30); do
  curl -sfk --resolve memo.nourri.localhost:443:127.0.0.1 https://memo.nourri.localhost/sante > /dev/null && break
  sleep 2
done
