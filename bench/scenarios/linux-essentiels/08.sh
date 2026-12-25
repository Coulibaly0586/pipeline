#!/usr/bin/env bash
# Chapitre 8 : ufw (SSH ouvert AVANT l'activation), état des ports
source "$(dirname "$0")/lib.sh"
sudo apt-get install -y -qq ufw > /dev/null
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow OpenSSH
sudo ufw allow 80/tcp
sudo ufw --force enable
sudo LANG=C ufw status verbose | tee ~/serveur/rapports/pare-feu.txt
sudo ss -ltnp | tee ~/serveur/rapports/ecoute.txt
