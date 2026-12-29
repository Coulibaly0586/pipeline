#!/usr/bin/env bash
# Jalon 2 : les deux alertes, chargées par Prometheus, et leurs tests
source "$(dirname "$0")/lib.sh"
cp "$S/prometheus/"* prometheus/
docker compose exec -T prometheus promtool check rules /etc/prometheus/alertes.yml
docker compose restart prometheus
attendre_egal inactive 120 etat_alerte MemoNotesDisparues
attendre_egal 1 60 requete 'up{job="memo"}'
