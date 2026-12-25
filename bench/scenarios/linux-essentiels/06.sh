#!/usr/bin/env bash
# Chapitre 6 : nginx, mises à jour de sécurité automatiques, ShellCheck
source "$(dirname "$0")/lib.sh"
sudo apt-get update -qq
sudo apt-get install -y -qq nginx > /dev/null
sudo systemctl enable --now nginx
dpkg -L nginx nginx-common > ~/serveur/rapports/nginx-fichiers.txt
sudo apt-get install -y -qq unattended-upgrades shellcheck > /dev/null
sudo dpkg-reconfigure -f noninteractive unattended-upgrades
