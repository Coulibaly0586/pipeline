#!/usr/bin/env bash
# Chapitre 1 : GitLab et son runner, le jeton d'accès, le projet Mémo poussé, le runner enregistré
source "$(dirname "$0")/lib.sh"
step=01-instance/steps/01-gitlab.md
run_block $step bash 0
block $step yaml 0 > compose.yaml
docker compose up -d
attendre_cmd 1200 curl -sf -o /dev/null http://127.0.0.1:8929/users/sign_in
run_block $step bash 2
attendre_cmd 60 jeton_valide

step=01-instance/steps/02-projet.md
mkdir -p memo && cp -r "$BENCH_REPO/projets/cicd-memo/." memo/      # la consigne le récupère depuis main
rm -rf memo/__pycache__ memo/tests/__pycache__
git -C memo init -q -b main
git -C memo add . && git -C memo commit -q -m "Mémo : code, tests et Dockerfile"
run_block $step bash 1
run_block $step bash 2
run_block $step bash 3
attendre_cmd 180 runner_en_ligne
