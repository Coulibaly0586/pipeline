#!/usr/bin/env bash
# infos.sh : l'état de Mémo en un coup d'œil
url="http://127.0.0.1:8097"
heure=$(date +%H:%M)
nombre=$(curl -s "$url/notes" | grep -o '"texte"' | wc -l)

echo "[$heure] Mémo : $url"
echo "Santé : $(curl -s "$url/sante")"
echo "Notes : $nombre"
