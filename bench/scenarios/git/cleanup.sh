#!/usr/bin/env bash
# Retire les dépôts créés hors du dossier de travail par le chapitre 7 (seulement ceux-là)
rm -rf "$HOME/depots/memo.git" "$HOME/collegue/memo"
rmdir "$HOME/depots" "$HOME/collegue" 2> /dev/null || true
