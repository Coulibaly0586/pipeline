#!/usr/bin/env bash
# Projet final, partie 3 : les sauvegardes, en réutilisant le script du chapitre 10
source "$(dirname "$0")/lib.sh"
sudo systemctl enable --now memo-equipe-sauvegarde.timer
sudo systemctl start memo-equipe-sauvegarde.service
