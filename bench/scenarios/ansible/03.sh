#!/usr/bin/env bash
# Chapitre 3 : group_vars, host_vars, et la page générée par un template
source "$(dirname "$0")/lib.sh"
mkdir -p group_vars host_vars templates
block 03-variables-templates/steps/01-variables.md yaml 0 > group_vars/web.yml
block 03-variables-templates/steps/01-variables.md yaml 1 > host_vars/web2.yml
block 03-variables-templates/steps/02-template.md html 0 > templates/index.html.j2
block 03-variables-templates/steps/02-template.md yaml 0 | replace_task "    - name: Page d'accueil provisoire" site.yml
ansible-playbook site.yml
idempotent
