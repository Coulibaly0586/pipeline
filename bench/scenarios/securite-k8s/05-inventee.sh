#!/usr/bin/env bash
# Contre-test : une recommandation inventée, absente du rapport : l'étape doit être refusée
source "$(dirname "$0")/lib.sh"
cp priorites.md /tmp/priorites.avant
echo "- 9.9.9 corriger : une recommandation qui n'existe pas dans le rapport de ce cluster." >> priorites.md
