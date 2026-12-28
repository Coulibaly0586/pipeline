#!/usr/bin/env bash
# Chapitre 2 : la zone memo.lab avec CoreDNS, puis une modification et trois réponses à reconnaître
source "$(dirname "$0")/lib.sh"
step=02-dns/steps/01-zone.md
mkdir -p dns
block $step text 0 > dns/Corefile
block $step text 1 > dns/memo.lab.zone
block $step yaml 0 | inserer_avant compose.yaml "networks:"
block $step yaml 1 | inserer_apres compose.yaml "    image: nicolaka/netshoot:v0.17"
docker compose up -d
attendre_cmd 60 resout www.memo.lab 10.10.1.10

block 02-dns/steps/02-modifier.md text 0 >> dns/memo.lab.zone
sed -i 's/2026122701/2026122702/' dns/memo.lab.zone
attendre_cmd 60 resout api.memo.lab 10.10.1.10
{
  echo "== un nom qui existe"
  docker compose exec -T outils dig @10.10.1.53 www.memo.lab | grep -E "status|IN"
  echo "== un nom inexistant"
  docker compose exec -T outils dig @10.10.1.53 inconnu.memo.lab | grep status
  echo "== un serveur muet"
  docker compose exec -T outils dig @10.10.1.99 +time=2 +tries=1 www.memo.lab | grep -i "timed out" || true
} | tee dns.txt
