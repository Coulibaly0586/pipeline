#!/usr/bin/env bash
# Contre-test du projet final : les sondes tournent, mais pas encore d'alerte ni de panne
source "$(dirname "$0")/lib.sh"
docker compose ps blackbox
