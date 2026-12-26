#!/usr/bin/env bash
# Projet final, parties 1 et 2 : la seconde instance « equipe », service et nginx (solution de référence : le cours n'en donne pas)
source "$(dirname "$0")/lib.sh"
P="$(dirname "$0")/projet"
id equipe > /dev/null 2>&1 || sudo useradd --system --home-dir /srv/equipe --shell /usr/sbin/nologin equipe
sudo install -d -o root -g root -m 755 /srv/equipe
sudo install -d -o equipe -g equipe -m 700 /srv/equipe/data
sudo install -d -o equipe -g equipe -m 755 /srv/equipe/sauvegardes
sudo install -m 644 "$P/memo-equipe.service" "$P/memo-equipe-sauvegarde.service" "$P/memo-equipe-sauvegarde.timer" /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now memo-equipe
for _ in $(seq 1 20); do curl -sf http://127.0.0.1:8081/sante > /dev/null && break; sleep 1; done
sudo install -m 644 "$P/equipe.nginx" /etc/nginx/sites-available/equipe
sudo ln -sf /etc/nginx/sites-available/equipe /etc/nginx/sites-enabled/equipe
sudo nginx -t
sudo systemctl reload nginx
sleep 1
curl -s -H 'Host: equipe.localhost' http://localhost/sante > /dev/null
