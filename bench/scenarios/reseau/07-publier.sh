#!/usr/bin/env bash
# Projet final, étape 2 : stats publié en HTTPS par le proxy, avec son propre certificat
source "$(dirname "$0")/lib.sh"
P="$(cd "$(dirname "$0")/projet" && pwd)"
cp "$P/stats.conf" proxy/conf.d/stats.conf
grep -q "tls/stats.crt" compose.yaml || printf '%s\n' \
  "      - ./tls/stats.crt:/etc/nginx/tls/stats.crt:ro" \
  "      - ./tls/stats.key:/etc/nginx/tls/stats.key:ro" | inserer_apres compose.yaml "      - ./tls/memo.key:/etc/nginx/tls/memo.key:ro"
bash -euo pipefail "$P/publier.sh"
