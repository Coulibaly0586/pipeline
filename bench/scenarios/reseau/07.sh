#!/usr/bin/env bash
# Projet final, étape 3 : stats derrière le pare-feu, comme Mémo
source "$(dirname "$0")/lib.sh"
P="$(cd "$(dirname "$0")/projet" && pwd)"
cp "$P/stats.nft" pare-feu/stats.nft
bash -euo pipefail "$P/proteger.sh"
attendre_cmd 90 sain stats
