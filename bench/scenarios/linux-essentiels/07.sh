#!/usr/bin/env bash
# Chapitre 7 : clé ed25519, connexion par clé, durcissement de sshd (fichier du cours)
source "$(dirname "$0")/lib.sh"
sudo apt-get install -y -qq openssh-server > /dev/null
sudo systemctl start ssh || true
mkdir -p ~/.ssh && chmod 700 ~/.ssh
[ -f ~/.ssh/id_ed25519 ] || ssh-keygen -q -t ed25519 -C "$(id -un)@serveur-memo" -f ~/.ssh/id_ed25519 -N ''
cat ~/.ssh/id_ed25519.pub >> ~/.ssh/authorized_keys
chmod 600 ~/.ssh/authorized_keys
block 07-ssh-cles/steps/02-durcir.md "" | sudo tee /etc/ssh/sshd_config.d/10-durcissement.conf > /dev/null
sudo sshd -t
sudo systemctl reload ssh || sudo systemctl restart ssh
