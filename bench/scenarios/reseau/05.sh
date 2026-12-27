#!/usr/bin/env bash
# Chapitre 5 : une AC, un certificat pour Mémo, puis HTTPS par le proxy
source "$(dirname "$0")/lib.sh"
step=05-tls/steps/01-autorite.md
run_block $step bash 0
block $step text 0 > tls/memo.ext
run_block $step bash 1

step=05-tls/steps/02-https.md
block $step nginx 0 > proxy/conf.d/memo.conf
block $step yaml 0 | inserer_apres compose.yaml "      - ./proxy/conf.d:/etc/nginx/conf.d:ro"
block $step yaml 1 | inserer_apres compose.yaml "    dns: [10.10.1.53]"
docker compose up -d
attendre_cmd 60 docker compose exec -T outils curl -sf --cacert /certs/ca.crt https://www.memo.lab/sante
