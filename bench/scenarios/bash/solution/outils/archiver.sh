#!/usr/bin/env bash
# archiver.sh : copie les notes dans un dossier dont le nom contient des espaces
destination="archives du jour"
copie="$destination/notes-$(date +%F).json"

mkdir -p "$destination"
cp data/notes.json "$copie"
echo "copie : $copie"
