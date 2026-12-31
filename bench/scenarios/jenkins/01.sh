#!/usr/bin/env bash
# Chapitre 1 : l'image et ses plugins figés, JCasC sans assistant, fermé aux anonymes
source "$(dirname "$0")/lib.sh"
mkdir -p jenkins
echo "JENKINS_ADMIN_PASSWORD=$(openssl rand -hex 16)" > .env
printf '.env\nagent_key*\n' > .gitignore
block 01-jenkins-en-code/steps/01-image.md text 0 > jenkins/plugins.txt
cp "$S/jenkins/Dockerfile" jenkins/Dockerfile
block 01-jenkins-en-code/steps/01-image.md yaml 0 > compose.yaml
cp "$S/casc-01.yaml" casc.yaml
docker compose up -d --build
attendre_jenkins
