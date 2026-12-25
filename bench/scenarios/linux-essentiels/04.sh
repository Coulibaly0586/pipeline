#!/usr/bin/env bash
# Chapitre 4 : Mémo en arrière-plan avec nohup, puis arrêt propre par SIGTERM
source "$(dirname "$0")/lib.sh"
cd ~/serveur/app
nohup python3 memo.py > ../logs/memo-manuel.log 2>&1 &
echo $! > ../logs/memo.pid
cd ~/serveur
wait_http http://127.0.0.1:8080/sante
ps -o pid,ppid,user,stat,etime,cmd -p "$(cat logs/memo.pid)" | tee rapports/processus.txt
kill -TERM "$(cat logs/memo.pid)"
sleep 2
