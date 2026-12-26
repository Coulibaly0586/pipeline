#!/usr/bin/env bash
# Retour à l'état du chapitre 2 après le contre-test
source "$(dirname "$0")/lib.sh"
mv /tmp/site.yml.avant site.yml
idempotent
