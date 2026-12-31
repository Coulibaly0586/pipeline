#!/usr/bin/env bash
# Chapitre 1 : Mémo démarré (port 8097), infos.sh, des notes, archiver.sh
source "$(dirname "$0")/lib.sh"
cp -r "$BENCH_REPO/projets/linux-serveur" app          # la consigne le récupère depuis main
MEMO_PORT=8097 MEMO_DATA_DIR="$HOME/memo-bash/data" nohup python3 app/memo.py > memo.log 2>&1 &
for _ in $(seq 30); do curl -sf -o /dev/null http://127.0.0.1:8097/sante && break; sleep 1; done
mkdir -p outils
install -m 644 "$S/outils/lib.sh" outils/lib.sh
outil infos.sh archiver.sh
for note in "Relancer le devis" "Réunion jeudi" "Commander du café"; do
  curl -s -o /dev/null -X POST -d "{\"texte\": \"$note\"}" http://127.0.0.1:8097/notes
done
