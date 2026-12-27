#!/usr/bin/env bash
# Projet final, étape 1 : le service stats, son nom et son certificat (solution de référence)
source "$(dirname "$0")/lib.sh"
P="$(cd "$(dirname "$0")/projet" && pwd)"
grep -q "^  stats:" compose.yaml || inserer_avant compose.yaml "networks:" < "$P/compose-stats.yaml"
cp "$P/stats.ext" tls/stats.ext
bash -euo pipefail "$P/nom.sh"
attendre_cmd 60 resout stats.memo.lab 10.10.1.10
attendre_cmd 90 sain stats
