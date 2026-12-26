#!/usr/bin/env bash
# Chapitre 5 : règles d'alerte, Alertmanager et Mailpit ; une vraie alerte, puis sa résolution
source "$(dirname "$0")/lib.sh"
step=05-alertes/steps/01-regles.md
mkdir -p alertmanager
block $step yaml 0 > prometheus/alertes.yml
block $step yaml 1 > alertmanager/alertmanager.yml
block $step yaml 2 > prometheus/prometheus.yml
block $step yaml 3 | inserer_avant compose.yaml "volumes:"
docker compose exec -T prometheus promtool check rules /etc/prometheus/alertes.yml
docker compose up -d
docker compose restart prometheus
attendre http://127.0.0.1:9090/api/v1/alertmanagers "alertmanager:9093" 120
attendre http://127.0.0.1:8025/ "" 60

# La panne : 30 % d'erreurs avec du trafic, jusqu'à l'e-mail d'alerte
curl -s -X POST -d '{"taux_erreur": 0.3}' http://127.0.0.1:8080/chaos > /dev/null
./charge.sh 100000 > /dev/null 2>&1 &
charge=$!
trap 'kill $charge 2> /dev/null || true' EXIT
fin=$(( SECONDS + 480 ))
until [ "$(mails FIRING MemoTropDErreurs)" -gt 0 ]; do
  (( SECONDS < fin )) || { echo "aucun e-mail FIRING après 8 min" >&2; exit 1; }
  sleep 10
done

# La réparation : le trafic continue, jusqu'à l'e-mail de résolution
curl -s -X POST -d '{}' http://127.0.0.1:8080/chaos > /dev/null
fin=$(( SECONDS + 720 ))
until [ "$(mails RESOLVED MemoTropDErreurs)" -gt 0 ]; do
  (( SECONDS < fin )) || { echo "aucun e-mail RESOLVED après 12 min" >&2; exit 1; }
  sleep 10
done
