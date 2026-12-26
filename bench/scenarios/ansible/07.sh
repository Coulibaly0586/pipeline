#!/usr/bin/env bash
# Chapitre 7 : ansible-lint, puis le déploiement serveur par serveur, vérifié, avec des tags
source "$(dirname "$0")/lib.sh"
run_block 07-qualite-deploiement/steps/01-lint.md bash 0
block 07-qualite-deploiement/steps/01-lint.md yaml 0 > .ansible-lint
ansible-lint --offline
block 07-qualite-deploiement/steps/02-progressif.md yaml 0 > site.yml
ansible-playbook site.yml
ansible-playbook site.yml --tags memo > /dev/null
idempotent
ansible-lint --offline
