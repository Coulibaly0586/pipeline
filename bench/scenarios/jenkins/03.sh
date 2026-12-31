#!/usr/bin/env bash
# Chapitre 3 : le serveur Git interne, Mémo et son Jenkinsfile, le job en code, le premier build vert
source "$(dirname "$0")/lib.sh"
mkdir -p git && cp "$S/git/Dockerfile" git/Dockerfile
cp "$S/compose-03.yaml" compose.yaml
docker compose up -d --build git
for _ in $(seq 30); do git ls-remote git://127.0.0.1:9418/memo.git > /dev/null 2>&1 && break; sleep 2; done
cp -r "$BENCH_REPO/projets/cicd-memo" memo          # la consigne le récupère depuis main
cp "$S/Jenkinsfile-03" memo/Jenkinsfile
git -C memo init -q -b main
git config --global user.name > /dev/null 2>&1 || git config --global user.name "Banc d'essai"
git config --global user.email > /dev/null 2>&1 || git config --global user.email "banc@example.org"
pousser "Mémo et son Jenkinsfile"

cp "$S/casc-03.yaml" casc.yaml
docker compose restart jenkins
attendre_jenkins memo
attendre_agent
mkdir -p outils
block 03-pipeline/steps/02-build.md bash 0 > outils/lancer.sh
chmod +x outils/lancer.sh
[ "$(./outils/lancer.sh memo)" = SUCCESS ]
