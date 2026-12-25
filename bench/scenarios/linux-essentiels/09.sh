#!/usr/bin/env bash
# Chapitre 9 : nginx en reverse proxy (configuration du cours), panne, diagnostic, réparation
source "$(dirname "$0")/lib.sh"
block 09-nginx-diagnostic-reseau/steps/01-reverse-proxy.md nginx | sudo tee /etc/nginx/sites-available/memo > /dev/null
sudo ln -sf /etc/nginx/sites-available/memo /etc/nginx/sites-enabled/memo
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl reload nginx
wait_http http://localhost/sante
curl -sI http://localhost/sante
sudo systemctl stop memo
curl -s -o /dev/null -w '%{http_code}\n' http://localhost/sante
run_block 09-nginx-diagnostic-reseau/steps/02-panne.md bash 1
sudo systemctl start memo
wait_http http://localhost/sante
