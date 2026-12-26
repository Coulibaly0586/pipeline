#!/usr/bin/env bash
# Les barrières de sécurité de Relais (solution de référence du banc)
set -uo pipefail
cd "$(dirname "$0")"
# shellcheck source=/dev/null
source ./outils.sh
echecs=0
barriere() {
  local nom="$1"; shift
  if "$@" > /dev/null 2>&1; then echo "✔ $nom"; else echo "✘ $nom"; echecs=$((echecs + 1)); fi
}
barriere "Gitleaks : aucun secret dans l'historique" gitleaks git --redact --no-banner .
barriere "Trivy : dépendances sans faille HIGH ni CRITICAL" trivy fs --quiet --scanners vuln --severity HIGH,CRITICAL --exit-code 1 requirements.txt
barriere "Semgrep : aucune faille connue dans le code" semgrep scan --config semgrep/regles.yml --metrics=off --error --quiet relais.py
barriere "Hadolint : Dockerfile propre" hadolint Dockerfile
barriere "Trivy : configuration sans faille HIGH ni CRITICAL" trivy config --quiet --severity HIGH,CRITICAL --exit-code 1 .
barriere "Trivy : image sans faille critique corrigeable" trivy image --quiet --scanners vuln --severity CRITICAL --ignore-unfixed --exit-code 1 relais:1.0.0
if [ "$echecs" -gt 0 ]; then echo "$echecs barrière(s) en échec"; exit 1; fi
echo "toutes les barrières sont vertes"
