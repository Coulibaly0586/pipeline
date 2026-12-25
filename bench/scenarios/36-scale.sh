#!/usr/bin/env bash
# Chapitre 36, étape 2 : 3 instances de Next.js derrière Traefik
source "$(dirname "$0")/lib.sh"

docker compose up -d --scale nextjs=3 2>/dev/null
for _ in $(seq 1 30); do
  n=$(curl -s http://localhost:8080/api/http/services/nextjs@docker \
      | python3 -c "import json,sys; print(len(json.load(sys.stdin)['loadBalancer']['servers']))" 2>/dev/null || echo 0)
  [ "$n" = 3 ] && break
  sleep 2
done
