#!/usr/bin/env bash
# Chapitre 6 : image d'origine reconstruite depuis l'historique, image durcie, conteneur en bonne santé
source "$(dirname "$0")/lib.sh"
premier=$(git rev-list --max-parents=0 HEAD)
git show "$premier:Dockerfile" | docker build -q -t vigie:avant -f - . > /dev/null
docker compose build -q
trivy image --quiet --scanners vuln --format json --output rapports/image-avant.json vigie:avant
docker compose up -d
for _ in $(seq 1 45); do
  [ "$(docker inspect -f '{{.State.Health.Status}}' "$(docker compose ps -q vigie)")" = healthy ] && exit 0
  sleep 2
done
echo "le conteneur n'est pas devenu healthy" >&2; docker compose logs >&2; exit 1
