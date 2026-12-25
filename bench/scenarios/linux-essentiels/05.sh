#!/usr/bin/env bash
# Chapitre 5 : l'unité du cours, une note, un plantage simulé, le journal
source "$(dirname "$0")/lib.sh"
block 05-systemd-journald/steps/01-unite.md ini | sudo tee /etc/systemd/system/memo.service > /dev/null
sudo systemctl daemon-reload
sudo systemctl enable --now memo
wait_http http://127.0.0.1:8080/sante
curl -s -X POST http://127.0.0.1:8080/notes -H 'Content-Type: application/json' -d '{"texte": "Premier service systemd"}'
sudo kill -9 "$(systemctl show memo -p MainPID --value)"
sleep 4
wait_http http://127.0.0.1:8080/sante
journalctl -u memo --no-pager | tee ~/serveur/rapports/journal-memo.txt > /dev/null
