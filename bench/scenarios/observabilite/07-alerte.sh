#!/usr/bin/env bash
# Projet final, partie 2 : l'alerte SondeEnEchec, ses tests, puis une vraie panne jusqu'aux e-mails
source "$(dirname "$0")/lib.sh"
P="$(cd "$(dirname "$0")/projet" && pwd)"
cp "$P/sondes.yml" "$P/sondes.test.yml" prometheus/
grep -q "^  - sondes.yml" prometheus/prometheus.yml || sed -i '/^  - slo.yml$/a\  - sondes.yml' prometheus/prometheus.yml
docker compose exec -T prometheus promtool check rules /etc/prometheus/sondes.yml
docker compose exec -T -w /etc/prometheus prometheus promtool test rules sondes.test.yml
docker compose restart prometheus
attendre http://127.0.0.1:9090/api/v1/rules "SondeEnEchec" 120
# La panne, vue de l'extérieur : Mémo arrêté jusqu'à l'e-mail, puis redémarré jusqu'à la résolution
docker compose stop memo
fin=$(( SECONDS + 300 ))
until [ "$(mails FIRING SondeEnEchec)" -gt 0 ]; do (( SECONDS < fin )) || { echo "pas d'e-mail FIRING" >&2; exit 1; }; sleep 5; done
docker compose start memo
fin=$(( SECONDS + 300 ))
until [ "$(mails RESOLVED SondeEnEchec)" -gt 0 ]; do (( SECONDS < fin )) || { echo "pas d'e-mail RESOLVED" >&2; exit 1; }; sleep 5; done
attendre http://127.0.0.1:8080/sante "ok" 60
