#!/usr/bin/env bash
# Chapitre 1 : Mémo (port 8098), l'environnement virtuel, requests figé, le premier appel
source "$(dirname "$0")/lib.sh"
cp -r "$BENCH_REPO/projets/linux-serveur" app          # la consigne le récupère depuis main
MEMO_PORT=8098 MEMO_DATA_DIR="$HOME/memo-py/data" nohup python3 app/memo.py > memo.log 2>&1 &
attendre http://127.0.0.1:8098/sante
python3 -m venv .venv
cp "$S/gitignore" .gitignore
cp "$S/requirements.txt" requirements.txt
.venv/bin/pip install -q -r requirements.txt
cp "$S/memoctl.py" memoctl.py
for note in "Relancer le devis" "Réunion jeudi" "Commander du café"; do
  curl -s -o /dev/null -X POST -d "{\"texte\": \"$note\"}" http://127.0.0.1:8098/notes
done
