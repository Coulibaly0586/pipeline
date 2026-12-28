#!/usr/bin/env bash
# Chapitre 3 : rapport JUnit et cache, puis un paquet en artefact et un graphe (needs)
source "$(dirname "$0")/lib.sh"
step=03-artefacts/steps/01-rapports.md
block $step yaml 0 > memo/.gitlab-ci.yml
run_block $step bash 0
attendre_pipeline "$(dernier_commit)" success
run_block $step bash 1
attendre_pipeline "$(dernier_commit)" success

step=03-artefacts/steps/02-paquet.md
block $step yaml 0 | remplacer_ligne memo/.gitlab-ci.yml "stages: [lint, test]"
block $step yaml 1 | inserer_apres_toutes memo/.gitlab-ci.yml "  stage: test"
block $step yaml 2 | ajouter memo/.gitlab-ci.yml
run_block $step bash 0
attendre_pipeline "$(dernier_commit)" success
