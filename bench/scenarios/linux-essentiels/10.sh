#!/usr/bin/env bash
# Chapitre 10 : script de sauvegarde (du cours), ShellCheck, timer, restauration
source "$(dirname "$0")/lib.sh"
block 10-scripts-sauvegardes/steps/01-script.md bash 0 > scripts/sauvegarde.sh
shellcheck scripts/sauvegarde.sh
sudo install -o root -g root -m 755 scripts/sauvegarde.sh /usr/local/bin/memo-sauvegarde
sudo install -d -o memo -g memo -m 755 /srv/memo/sauvegardes
block 10-scripts-sauvegardes/steps/02-timer.md ini 0 | sudo tee /etc/systemd/system/memo-sauvegarde.service > /dev/null
block 10-scripts-sauvegardes/steps/02-timer.md ini 1 | sudo tee /etc/systemd/system/memo-sauvegarde.timer > /dev/null
sudo systemctl daemon-reload
sudo systemctl enable --now memo-sauvegarde.timer
sudo systemctl start memo-sauvegarde.service
run_block 10-scripts-sauvegardes/steps/03-restauration.md bash 0
