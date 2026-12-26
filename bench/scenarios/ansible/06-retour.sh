#!/usr/bin/env bash
# Retour : les secrets de nouveau chiffrés
source "$(dirname "$0")/lib.sh"
ansible-vault encrypt group_vars/web/vault.yml
