#!/usr/bin/env bash
# Chapitre 2 : premier playbook (nginx), une page d'accueil, l'idempotence
source "$(dirname "$0")/lib.sh"
block 02-playbook/steps/01-nginx.md yaml 0 > site.yml
ansible-playbook site.yml --syntax-check
ansible-playbook site.yml
block 02-playbook/steps/02-idempotence.md yaml 0 | append_task site.yml
ansible-playbook site.yml
idempotent
