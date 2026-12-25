#!/usr/bin/env bash
# Chapitre 2 : utilisateur de service, groupe d'équipe, /srv/memo, secret en umask 077
source "$(dirname "$0")/lib.sh"
sudo useradd --system --home-dir /srv/memo --shell /usr/sbin/nologin memo
sudo groupadd deploiement
sudo usermod -aG deploiement "$USER"
run_block 02-droits-proprietaires/steps/02-srv.md bash 0
sudo cp ~/serveur/app/memo.py /srv/memo/app/memo.py
sudo chmod 644 /srv/memo/app/memo.py
(umask 077; echo "MEMO_API_KEY=$(openssl rand -base64 24)" > config/secret.env)
