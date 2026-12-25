#!/usr/bin/env bash
# Chapitre 2 : scan de l'historique, fuite documentée, hook pre-commit (du cours)
source "$(dirname "$0")/lib.sh"
gitleaks git --redact --report-format json --report-path rapports/gitleaks.json . || true
{
  echo "# Jeton GitHub de config/alertes.env : révoqué le $(date +%F), remplacé par un secret de la CI"
  python3 -c "import json; [print(f['Fingerprint']) for f in json.load(open('rapports/gitleaks.json'))]"
} >> .gitleaksignore
gitleaks git --redact --no-banner .
git add .gitleaksignore && git commit -q -m "Documente le jeton révoqué"
block 02-secrets/steps/03-hook.md bash 0 > .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
