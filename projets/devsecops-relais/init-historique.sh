#!/usr/bin/env bash
# Crée l'historique Git de Relais : une clé d'accès commitée par erreur, puis « retirée »...
# mais toujours dans l'historique. La clé est FACTICE : elle a seulement la forme d'une vraie.
set -euo pipefail
cd "$(dirname "$0")"
[ -d .git ] && { echo "dépôt Git déjà initialisé"; exit 0; }

export GIT_AUTHOR_NAME="Équipe Relais" GIT_AUTHOR_EMAIL="equipe@relais.example"
export GIT_COMMITTER_NAME="$GIT_AUTHOR_NAME" GIT_COMMITTER_EMAIL="$GIT_AUTHOR_EMAIL"
git init -q -b main
commit() { GIT_AUTHOR_DATE="$1" GIT_COMMITTER_DATE="$1" git commit -q -m "$2"; }

mkdir -p config
# Clé factice, assemblée ici pour ne pas apparaître en clair dans le dépôt Pipeline
debut="AKIA"
printf 'AWS_ACCESS_KEY_ID=%s%s\nAWS_REGION=eu-west-3\n' "$debut" "Q4RZ7XW2PLKKMN3T" > config/stockage.env
git add relais.py requirements.txt Dockerfile config/stockage.env
commit "2026-11-10T10:20:00+01:00" "Première version de Relais"

printf 'AWS_REGION=eu-west-3\n' > config/stockage.env
git add config/stockage.env
commit "2026-11-11T16:05:00+01:00" "Retire la clé du fichier de configuration"

printf '# Relais\n\nUne petite API de webhooks.\n' > LISEZMOI.md
git add LISEZMOI.md
commit "2026-11-12T09:30:00+01:00" "Ajoute le LISEZMOI"

# Ce script et le README servent seulement à préparer le dépôt : on les retire
rm -f README.md "$0"
git log --oneline
