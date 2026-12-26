#!/usr/bin/env bash
# Retour : le vrai test
source "$(dirname "$0")/lib.sh"
mv /tmp/slo.test.avant prometheus/slo.test.yml
docker compose exec -T -w /etc/prometheus prometheus promtool test rules slo.test.yml
