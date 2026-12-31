#!/usr/bin/env bash
# Projet final : le groupe vert, la bascule mesurée, le retour arrière
source "$(dirname "$0")/lib.sh"
echo 'map $host $actif { default memo_bleu; }' > nginx/actif.inc
cp "$S/compose-final.yaml" compose.yaml
cp "$S/memo-final.conf" nginx/memo.conf
docker compose up -d --build
for s in memo-vert1 memo-vert2 memo-vert3; do
  for _ in $(seq 30); do docker compose exec -T proxy wget -qO- "http://$s:8080/sante" > /dev/null 2>&1 && break; sleep 2; done
done
recharger
install -m 755 "$S/basculer.sh" basculer.sh
for i in $(seq 300); do
  curl -s -o /dev/null -m 2 -w '%{http_code}\n' http://127.0.0.1:8090/api/sante
  sleep 0.05
done > mesure-bascule.txt &
mesure=$!
sleep 3
./basculer.sh vert
wait "$mesure"
sort mesure-bascule.txt | uniq -c
