#!/usr/bin/env bash
# Projet final, partie 1 : web3, créé comme les autres, ajouté à l'inventaire, configuré par le playbook
source "$(dirname "$0")/lib.sh"
docker rm -f web3 > /dev/null 2>&1 || true
bash -euo pipefail -c "$(block 08-projet-final/theory.md bash 0)"
attendre_ssh 2203
grep -q '^web3 ' inventaire.ini || sed -i '/^web2 /a web3 ansible_port=2203' inventaire.ini
ansible-playbook site.yml
