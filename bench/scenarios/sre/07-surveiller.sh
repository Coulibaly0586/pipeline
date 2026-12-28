#!/usr/bin/env bash
# Projet final, étape 1 : stats, sa collecte, ses alertes et ses fiches (solution de référence)
source "$(dirname "$0")/lib.sh"
P="$(cd "$(dirname "$0")/projet" && pwd)"
grep -q "^  stats:" compose.yaml || inserer_avant compose.yaml "  prometheus:" < "$P/compose-stats.yaml"
grep -q "job_name: stats" prometheus/prometheus.yml || ajouter prometheus/prometheus.yml < "$P/job-stats.yaml"
grep -q "name: stats$" prometheus/alertes.yml || ajouter prometheus/alertes.yml < "$P/alertes-stats.yaml"
cp "$P/stats-erreurs.md" "$P/stats-injoignable.md" runbooks/
docker compose up -d --build stats
docker compose exec -T prometheus promtool check rules /etc/prometheus/alertes.yml
docker compose restart prometheus
attendre_cmd 120 sh -c "curl -sG http://127.0.0.1:9090/api/v1/query --data-urlencode 'query=up{job=\"stats\"}' | grep -q '\"1\"'"
