#!/usr/bin/env bash
# Chapitre 4 : workflow et règles sur une branche, une merge request, une variable protégée, la fusion
source "$(dirname "$0")/lib.sh"
step=04-regles/steps/01-merge-request.md
run_block $step bash 0
block $step yaml 0 | inserer_apres_toutes memo/.gitlab-ci.yml "stages: [lint, test, build]"
block $step yaml 1 | inserer_apres_toutes memo/.gitlab-ci.yml "  stage: build"
run_block $step bash 1
attendre_cmd 60 run_block $step bash 2        # juste après le push, GitLab peut refuser la merge request : réessayer
attendre_pipeline "$(dernier_commit)" success

step=04-regles/steps/02-variables.md
run_block $step bash 0
block $step yaml 0 | ajouter memo/.gitlab-ci.yml
run_block $step bash 1
attendre_pipeline "$(dernier_commit)" success
run_block $step bash 2
attendre_pipeline "$(dernier_commit)" success main
