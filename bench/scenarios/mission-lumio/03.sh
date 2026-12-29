#!/usr/bin/env bash
# Jalon 3 : la main courante, les notes du matin à l'abri, puis le retour à la 2.1.0 et leur réintégration
source "$(dirname "$0")/lib.sh"
noter "Alerte MemoNotesDisparues (critique) : $(nb_notes) notes au lieu de 6."
noter "Version affichée : $(curl -s http://127.0.0.1:8096/sante | python3 -c 'import json, sys; print(json.load(sys.stdin)["version"])'), MEMO_DATA_DIR=$(docker compose exec -T memo printenv MEMO_DATA_DIR)."
docker compose cp memo:/var/lib/memo/notes.json livrables/notes-incident.json
noter "Les notes écrites depuis la mise en production sont copiées dans livrables/notes-incident.json."

sed -i 's/^MEMO_VERSION=.*/MEMO_VERSION=2.1.0/' .env
docker compose up -d memo
attendre_memo
noter "Retour à la 2.1.0 : $(nb_notes) notes."
python3 -c "import json; [print(json.dumps({'texte': n['texte']}, ensure_ascii=False)) for n in json.load(open('livrables/notes-incident.json'))]" |
  while read -r note; do curl -s -o /dev/null -X POST -d "$note" http://127.0.0.1:8096/notes; done
attendre_egal inactive 120 etat_alerte MemoNotesDisparues
noter "Notes de l'incident réintégrées : $(nb_notes) notes. L'alerte est retombée. Inès prévenue."
cat livrables/main-courante.md
