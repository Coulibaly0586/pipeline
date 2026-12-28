#!/usr/bin/env bash
# Chapitre 2 : le premier pipeline, puis un échec au lint et sa correction
source "$(dirname "$0")/lib.sh"
step=02-pipeline/steps/01-premier.md
block $step yaml 0 > memo/.gitlab-ci.yml
run_block $step bash 0
attendre_pipeline "$(dernier_commit)" success

step=02-pipeline/steps/02-echec.md
run_block $step bash 0
attendre_pipeline "$(dernier_commit)" failed
run_block $step bash 1
run_block $step bash 2
attendre_pipeline "$(dernier_commit)" success
