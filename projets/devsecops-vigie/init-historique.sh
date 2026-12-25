#!/usr/bin/env bash
# Crée l'historique Git de Vigie, tel qu'une équipe pressée l'aurait laissé :
# un jeton d'accès commité par erreur, puis « retiré »... mais toujours dans l'historique.
# Le jeton est FACTICE (il ne donne accès à rien) : il a seulement la forme d'un vrai.
set -euo pipefail
cd "$(dirname "$0")"
[ -d .git ] && { echo "dépôt Git déjà initialisé"; exit 0; }

export GIT_AUTHOR_NAME="Équipe Vigie" GIT_AUTHOR_EMAIL="equipe@vigie.example"
export GIT_COMMITTER_NAME="$GIT_AUTHOR_NAME" GIT_COMMITTER_EMAIL="$GIT_AUTHOR_EMAIL"
git init -q -b main
commit() { GIT_AUTHOR_DATE="$1" GIT_COMMITTER_DATE="$1" git commit -q -m "$2"; }

mkdir -p config
# Jeton factice, assemblé ici pour ne pas apparaître en clair dans le dépôt Pipeline
prefixe="ghp"
printf 'GITHUB_TOKEN=%s_%s\nALERTES_URL=https://hooks.example.org/vigie\n' "$prefixe" "R8xV2kQ7mN4pL9sT1wY6zA3bC5dE0fG8hJ2k" > config/alertes.env
git add app.py requirements.txt Dockerfile docker-compose.yml config/alertes.env
commit "2026-11-02T09:14:00+01:00" "Première version de Vigie"

printf 'ALERTES_URL=https://hooks.example.org/vigie\n' > config/alertes.env
git add config/alertes.env
commit "2026-11-03T17:42:00+01:00" "Retire le jeton du fichier de configuration"

printf '# Vigie\n\nUne petite API de surveillance de sites.\n' > LISEZMOI.md
git add LISEZMOI.md
commit "2026-11-05T11:05:00+01:00" "Ajoute le LISEZMOI"

# Ce script et le README servent seulement à préparer le dépôt : on les retire
rm -f README.md "$0"
git log --oneline
