#!/bin/sh
# =================================================================
#  Alertmanager : sa configuration ne lit pas les variables d'environnement.
#  Ce script l'écrit au démarrage à partir du .env, puis lance Alertmanager.
#
#  ALERT_EMAIL_TO   destinataire des alertes (vide : alertes visibles dans
#                   Prometheus et Grafana, mais aucun e-mail envoyé)
#  SMTP_SMARTHOST   serveur:port, par exemple smtp.gmail.com:587
#  SMTP_FROM        expéditeur, par exemple alertes@exemple.fr
#  SMTP_USERNAME / SMTP_PASSWORD   identifiants SMTP (Gmail : mot de passe d'application)
#  SMTP_REQUIRE_TLS  true par défaut ; false seulement pour un serveur de test local
# =================================================================
set -eu
CONFIG=/tmp/alertmanager.yml

# Valeur entre apostrophes en YAML : une apostrophe s'écrit ''
q() { printf "'%s'" "$(printf '%s' "$1" | sed "s/'/''/g")"; }

if [ -z "${ALERT_EMAIL_TO:-}" ]; then
  echo "alertmanager : ALERT_EMAIL_TO est vide, aucune alerte ne sera envoyée par e-mail" >&2
  cat > "$CONFIG" <<EOF
route:
  receiver: aucun
receivers:
  - name: aucun
EOF
else
  : "${SMTP_SMARTHOST:?définis SMTP_SMARTHOST (serveur:port)}"
  : "${SMTP_FROM:?définis SMTP_FROM}"
  case "${SMTP_REQUIRE_TLS:-true}" in true|false) ;; *) echo "SMTP_REQUIRE_TLS : true ou false" >&2; exit 1 ;; esac
  cat > "$CONFIG" <<EOF
global:
  smtp_smarthost: $(q "$SMTP_SMARTHOST")
  smtp_from: $(q "$SMTP_FROM")
  smtp_auth_username: $(q "${SMTP_USERNAME:-}")
  smtp_auth_password: $(q "${SMTP_PASSWORD:-}")
  smtp_require_tls: ${SMTP_REQUIRE_TLS:-true}

route:
  receiver: email
  group_by: [alertname]
  group_wait: 30s
  group_interval: 5m
  # Une alerte qui dure est rappelée toutes les 4 h, pas toutes les 5 minutes
  repeat_interval: 4h

receivers:
  - name: email
    email_configs:
      - to: $(q "$ALERT_EMAIL_TO")
        send_resolved: true
        headers:
          Subject: '[Pipeline] {{ if eq .Status "firing" }}ALERTE{{ else }}Résolu{{ end }} : {{ .CommonAnnotations.summary }}'
EOF
fi

# « check » : seulement valider la configuration produite (utilisé par la CI)
if [ "${1:-}" = "check" ]; then
  exec amtool check-config "$CONFIG"
fi
exec /bin/alertmanager --config.file="$CONFIG" --storage.path=/alertmanager "$@"
