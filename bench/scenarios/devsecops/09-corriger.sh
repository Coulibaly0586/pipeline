#!/usr/bin/env bash
# Projet final, partie 2 : les corrections (code, dépendances, fuite documentée)
source "$(dirname "$0")/lib.sh"
P="$(cd "$(dirname "$0")/projet" && pwd)"
cd ~/relais
cp "$P/relais.py" "$P/requirements.txt" .
{
  echo "# Clé AWS fuitée le 2026-11-10 : révoquée le 2026-11-11 dans la console AWS, puis retirée du dépôt."
  python3 -c "import json; print('\n'.join(f['Fingerprint'] for f in json.load(open('rapports/gitleaks.json'))))"
} > .gitleaksignore
git add relais.py requirements.txt .gitleaksignore semgrep
git -c user.name=Banc -c user.email=banc@example.com commit -qm "Corrige les failles de l'audit : pickle, MD5, random, dépendances"
