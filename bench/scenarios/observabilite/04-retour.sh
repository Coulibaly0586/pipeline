#!/usr/bin/env bash
# Retour : le socket de nouveau en lecture seule
source "$(dirname "$0")/lib.sh"
mv /tmp/compose.avant compose.yaml
