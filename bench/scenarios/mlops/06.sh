#!/usr/bin/env bash
# Projet final : réentraîner sur la saison sèche, promouvoir sur les prêts récents, savoir revenir en arrière
source "$(dirname "$0")/lib.sh"
cp "$P/reentrainer.sh" "$P/retour_arriere.sh" "$P/RUNBOOK.md" "$P/FICHE_MODELE.md" .
chmod +x reentrainer.sh retour_arriere.sh
./reentrainer.sh
