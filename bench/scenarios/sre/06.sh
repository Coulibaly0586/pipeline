#!/usr/bin/env bash
# Chapitre 6 : le processus de Mémo plante et redémarre ; puis l'alerte de test et la veille
source "$(dirname "$0")/lib.sh"
step=06-resilience/steps/01-plantage.md
mkdir -p experiences
(for i in $(seq 1 30); do
   curl -s -m 1 -o /dev/null -w "$(date -u +%T) %{http_code}\n" http://127.0.0.1:8080/sante || echo "$(date -u +%T) échec"
   sleep 1
 done) > experiences/mesures.txt &
mesure=$!
sleep 3
docker compose exec -T memo sh -c 'kill 1' || true
wait "$mesure"
echo "secondes sans réponse : $(grep -vc ' 200' experiences/mesures.txt || true)"
attendre_cmd 60 curl -sf http://127.0.0.1:8080/sante
block $step markdown 0 > experiences/plantage.md

step=06-resilience/steps/02-tester-astreinte.md
docker compose exec -T alertmanager amtool --alertmanager.url=http://127.0.0.1:9093 alert add \
  alertname=TestAstreinte severity=critique --annotation='summary="Test de la chaîne d astreinte"'
attendre_cmd 60 plus_de_notif TestAstreinte firing 0
block $step yaml 0 | ajouter prometheus/alertes.yml
block $step yaml 1 | inserer_apres alertmanager/alertmanager.yml "  routes:"
block $step yaml 2 | inserer_avant alertmanager/alertmanager.yml "inhibit_rules:"
docker compose exec -T prometheus promtool check rules /etc/prometheus/alertes.yml
docker compose exec -T alertmanager amtool check-config /etc/alertmanager/alertmanager.yml
docker compose restart prometheus alertmanager
attendre_cmd 120 plus_de_notif Watchdog firing 0
