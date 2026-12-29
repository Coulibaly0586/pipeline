#!/usr/bin/env bash
# Fin de la mission : le post-mortem sans reproche est remis, puis le plan revérifie ce qui doit tenir jusqu'au bout
source "$(dirname "$0")/lib.sh"
cp /tmp/post-mortem-lumio.md livrables/post-mortem.md
docker compose ps
