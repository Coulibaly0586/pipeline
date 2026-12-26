#!/usr/bin/env bash
# Contre-test : le fichier des secrets est déchiffré (en clair) : l'étape doit être refusée
source "$(dirname "$0")/lib.sh"
ansible-vault decrypt group_vars/web/vault.yml
