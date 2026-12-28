#!/usr/bin/env bash
# Chapitre 5 : le socket Docker pour les jobs, l'image dans le registre, puis la version 1.0.0
source "$(dirname "$0")/lib.sh"
step=05-registre/steps/01-image.md
run_block $step bash 0
block $step yaml 0 | ajouter memo/.gitlab-ci.yml
run_block $step bash 1
attendre_pipeline "$(dernier_commit)" success main

step=05-registre/steps/02-version.md
block $step yaml 0 | ajouter memo/.gitlab-ci.yml
run_block $step bash 0
attendre_pipeline "$(dernier_commit)" success main
attendre_pipeline "$(dernier_commit)" success v1.0.0
run_block $step bash 1
