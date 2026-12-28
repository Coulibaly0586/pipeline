#!/usr/bin/env bash
# Projet final, étape 2 : le routage de l'équipe stats, puis l'exercice de panne jusqu'à la résolution
source "$(dirname "$0")/lib.sh"
P="$(cd "$(dirname "$0")/projet" && pwd)"
grep -q "stats-astreinte" alertmanager/alertmanager.yml || {
  inserer_apres alertmanager/alertmanager.yml "  routes:" < "$P/route-stats.yaml"
  inserer_avant alertmanager/alertmanager.yml "inhibit_rules:" < "$P/receiver-stats.yaml"
}
docker compose exec -T alertmanager amtool check-config /etc/alertmanager/alertmanager.yml
docker compose restart alertmanager
attendre_cmd 60 curl -sf http://127.0.0.1:9093/-/ready

date -u +%H:%M > /tmp/debut-exercice
n=$(compte_notif StatsErreurs firing)
curl -s -X POST -d '{"taux_erreur": 0.5}' http://127.0.0.1:8081/chaos > /dev/null
attendre_notif StatsErreurs firing "$n" 180 8081
n=$(compte_notif StatsErreurs resolved)
curl -s -X POST -d '{}' http://127.0.0.1:8081/chaos > /dev/null
attendre_notif StatsErreurs resolved "$n" 240 8081
