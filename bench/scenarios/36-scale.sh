#!/usr/bin/env bash
# Chapitre 36, étape 2 : 3 instances de Next.js derrière Traefik
source "$(dirname "$0")/lib.sh"

docker compose up -d --scale nextjs=3 2>/dev/null

# Traefik inscrit les instances avant qu'elles écoutent (502 possible) :
# on attend qu'il en voie 3 ET que 6 requêtes de suite répondent 200.
for _ in $(seq 1 30); do
  n=$(curl -s http://localhost:8080/api/http/services/nextjs@docker \
      | python3 -c "import json,sys; print(len(json.load(sys.stdin)['loadBalancer']['servers']))" 2>/dev/null || echo 0)
  [ "$n" = 3 ] && break
  sleep 2
done
ok=0
for _ in $(seq 1 60); do
  code=$(curl -sk -o /dev/null -w '%{http_code}' --resolve nourri.localhost:443:127.0.0.1 https://nourri.localhost || true)
  if [ "$code" = 200 ]; then ok=$((ok + 1)); else ok=0; fi
  [ "$ok" -ge 6 ] && exit 0
  sleep 1
done
echo "le site ne répond pas 200 de façon stable après le scale" >&2
exit 1
