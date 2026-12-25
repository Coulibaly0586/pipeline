#!/usr/bin/env bash
# Chapitre 1 : arborescence, code de Mémo (copie du dépôt : la même que sur main), inventaire
source "$(dirname "$0")/lib.sh"
mkdir -p ~/serveur/{app,config,scripts,rapports,logs,sauvegardes}
cp "$BENCH_REPO/projets/linux-serveur/memo.py" app/memo.py
python3 app/memo.py > /dev/null 2>&1 &
pid=$!
wait_http http://127.0.0.1:8080/sante
curl -s http://127.0.0.1:8080/sante | tee rapports/premier-essai.json
kill "$pid"; wait "$pid" || true
run_block 01-shell-arborescence/steps/03-systeme.md bash 1
