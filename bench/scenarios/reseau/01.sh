#!/usr/bin/env bash
# Chapitre 1 : deux réseaux isolés, puis le proxy relié aux deux
source "$(dirname "$0")/lib.sh"
step=01-adresses/steps/01-reseaux.md
mkdir -p app && cp -r "$BENCH_REPO/projets/obs-memo/." app/      # la consigne le récupère depuis main
block $step yaml 0 > compose.yaml
docker compose up -d --build
attendre_cmd 90 sain memo
docker compose exec -T outils ip route | tee routes.txt

step=01-adresses/steps/02-passerelle.md
block $step yaml 0 | inserer_avant compose.yaml "networks:"
docker compose up -d
attendre_cmd 60 docker compose exec -T proxy wget -qO- http://10.10.2.10:8080/sante
block $step text 0 > adresses.txt
