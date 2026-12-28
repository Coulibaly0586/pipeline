#!/usr/bin/env bash
# Chapitre 4 : nginx en proxy inverse devant Mémo, puis un 502 et un 504
source "$(dirname "$0")/lib.sh"
step=04-http/steps/01-proxy.md
mkdir -p proxy/conf.d
block $step nginx 0 > proxy/conf.d/memo.conf
block $step yaml 0 | inserer_apres compose.yaml "    image: nginx:1.29-alpine"
docker compose up -d proxy
attendre_cmd 60 docker compose exec -T outils curl -sf http://www.memo.lab/sante

step=04-http/steps/02-erreurs.md
run_block $step bash 0
attendre_cmd 90 sain memo
run_block $step bash 1
