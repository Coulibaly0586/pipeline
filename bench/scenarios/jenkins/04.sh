#!/usr/bin/env bash
# Chapitre 4 : le jeton de publication, en identifiant, utilisé et masqué
source "$(dirname "$0")/lib.sh"
echo "MEMO_JETON=$(openssl rand -hex 20)" >> .env
cp "$S/compose-final.yaml" compose.yaml
cp "$S/casc-04.yaml" casc.yaml
docker compose up -d
docker compose restart jenkins
attendre_jenkins memo
attendre_agent
cp "$S/Jenkinsfile-04" memo/Jenkinsfile
pousser "Étape Publier, avec le jeton"
[ "$(./outils/lancer.sh memo)" = SUCCESS ]
