#!/usr/bin/env bash
# Chapitre 1 : Ansible, deux serveurs systemd joignables en SSH, inventaire et ansible.cfg
source "$(dirname "$0")/lib.sh"
run_block 01-premiers-pas/steps/01-installer.md bash 0
run_block 01-premiers-pas/steps/02-serveurs.md bash 0
block 01-premiers-pas/steps/02-serveurs.md dockerfile 0 > lab/Dockerfile
run_block 01-premiers-pas/steps/02-serveurs.md bash 1
attendre_ssh 2201
attendre_ssh 2202
block 01-premiers-pas/steps/03-inventaire.md ini 0 > inventaire.ini
block 01-premiers-pas/steps/03-inventaire.md ini 1 > ansible.cfg
ansible all -m ping
