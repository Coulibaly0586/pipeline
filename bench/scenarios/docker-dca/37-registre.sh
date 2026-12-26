#!/usr/bin/env bash
# Avant le projet final : le registre privé des chapitres 17 et 21 (le banc ne rejoue pas les
# chapitres 16 à 26), monté avec les blocs du cours : utilisateurs, nom, certificats, HTTPS, connexion
source "$(dirname "$0")/lib.sh"
# Exécute un bloc du cours, comme le terminal d'un élève
run_block() { local body; body=$(python3 "$BENCH_REPO/bench/block.py" docker-dca "$@"); bash -euo pipefail -c "$body"; }
run_block 17-registre-authentification/steps/01-htpasswd.md bash 0
grep -q "registry.nourri.local" /etc/hosts || run_block 21-registre-tls/steps/01-nom.md bash 0
run_block 21-registre-tls/steps/02-certificats.md bash 0
run_block 21-registre-tls/steps/03-https.md bash 0
for _ in $(seq 1 20); do
  curl -s -o /dev/null --cacert ~/registry/certs/ca.crt https://registry.nourri.local:5000/v2/ && break
  sleep 1
done
run_block 21-registre-tls/steps/04-client.md bash 0
