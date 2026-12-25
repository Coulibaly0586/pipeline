#!/usr/bin/env bash
# Chapitre 5 : analyses d'origine, puis Dockerfile et Compose du cours, secret en fichier
source "$(dirname "$0")/lib.sh"
hadolint Dockerfile > rapports/hadolint-avant.txt || true
trivy config --format json --output rapports/config-avant.json .
block 05-dockerfile-compose/steps/01-analyser.md yaml 0 > semgrep/compose.yml
semgrep scan --config semgrep/compose.yml --metrics=off --json --output rapports/compose-avant.json docker-compose.yml
block 05-dockerfile-compose/steps/02-corriger.md dockerfile 0 > Dockerfile
block 05-dockerfile-compose/steps/02-corriger.md yaml 0 > docker-compose.yml
mkdir -p secrets
(umask 077; openssl rand -base64 24 > secrets/admin_password.txt)
echo "secrets/" >> .gitignore
git add Dockerfile docker-compose.yml semgrep/compose.yml .gitignore
git commit -q -m "Durcit le Dockerfile et le Compose"
