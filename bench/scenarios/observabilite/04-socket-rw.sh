#!/usr/bin/env bash
# Contre-test : le socket Docker monté en lecture-écriture pour Alloy : l'étape doit être refusée
source "$(dirname "$0")/lib.sh"
cp compose.yaml /tmp/compose.avant
sed -i 's|/var/run/docker.sock:/var/run/docker.sock:ro|/var/run/docker.sock:/var/run/docker.sock|' compose.yaml
grep -q "docker.sock:/var/run/docker.sock *#" compose.yaml
