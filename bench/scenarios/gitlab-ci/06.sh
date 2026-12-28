#!/usr/bin/env bash
# Chapitre 6 : des modèles (include, extends), puis la recette automatique et la production manuelle
source "$(dirname "$0")/lib.sh"
step=06-deployer/steps/01-modeles.md
run_block $step bash 0
block $step yaml 0 > memo/ci/modeles.yml
block $step yaml 1 > memo/.gitlab-ci.yml
run_block $step bash 1
attendre_pipeline "$(dernier_commit)" success main

step=06-deployer/steps/02-environnements.md
block $step yaml 0 | ajouter memo/.gitlab-ci.yml
run_block $step bash 0
attendre_pipeline "$(dernier_commit)" success main
run_block $step bash 1
attendre_pipeline "$(dernier_commit)" manual v1.1.0
run_block $step bash 2
attendre_pipeline "$(dernier_commit)" success v1.1.0
