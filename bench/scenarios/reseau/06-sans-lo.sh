#!/usr/bin/env bash
# Contre-test : sans « iif lo accept », le healthcheck de Mémo est jeté : Mémo doit passer unhealthy
source "$(dirname "$0")/lib.sh"
grep -v 'iif "lo" accept' pare-feu/memo.nft > /tmp/sans-lo.nft
nft_charger memo /tmp/sans-lo.nft
attendre_cmd 90 malade memo
