#!/usr/bin/env bash
# Chapitre 5 : journaux JSON, résumé du journal, compteurs internes
source "$(dirname "$0")/lib.sh"
cp "$S/memo-05.conf" nginx/memo.conf
recharger
mkdir -p outils && install -m 755 "$S/journal.sh" outils/journal.sh
for i in $(seq 5); do curl -s -o /dev/null http://127.0.0.1:8090/api/sante; done
./outils/journal.sh
