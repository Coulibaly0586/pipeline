#!/usr/bin/env bash
# Contre-test du projet final : seul le debug est coupé (la correction doit être refusée)
source "$(dirname "$0")/lib.sh"
curl -s http://127.0.0.1:8040/debug | grep -q mot_de_passe              # la faille existe bien au départ
mkdir -p audit && cp "$P/constats.csv" audit/
regler debug false
