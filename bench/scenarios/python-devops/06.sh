#!/usr/bin/env bash
# Chapitre 6 : l'exporteur Prometheus, en arrière-plan sur le port 9198
source "$(dirname "$0")/lib.sh"
cp "$S/exporteur.py" exporteur.py
.venv/bin/pip install -q -r requirements.txt
nohup .venv/bin/python exporteur.py > exporteur.log 2>&1 &
attendre http://127.0.0.1:9198/metrics
