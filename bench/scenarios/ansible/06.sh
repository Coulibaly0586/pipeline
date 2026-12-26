#!/usr/bin/env bash
# Chapitre 6 : le jeton chiffré par Vault, déposé en 600 et chargé par le service
source "$(dirname "$0")/lib.sh"
step=06-vault/steps/01-chiffrer.md
run_block $step bash 0
block $step ini 0 | insert_after "[defaults]" ansible.cfg
run_block $step bash 1
block $step yaml 0 >> group_vars/web/vars.yml

step=06-vault/steps/02-deposer.md
block $step ini 0 > roles/memo/templates/memo.env.j2
block $step yaml 0 | insert_task "- name: Installer le service systemd" roles/memo/tasks/main.yml
block $step ini 1 | insert_after "Environment=MEMO_PORT={{ memo_port }} MEMO_DATA_DIR={{ memo_dossier }}/data" roles/memo/templates/memo.service.j2
ansible-playbook site.yml
out=$(ansible-playbook site.yml -v 2>&1)
jeton=$(ansible-vault view group_vars/web/vault.yml | sed -n 's/^vault_memo_jeton: //p')
if grep -q "$jeton" <<< "$out"; then echo "le jeton apparaît dans la sortie" >&2; exit 1; fi
idempotent
