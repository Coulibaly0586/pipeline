#!/usr/bin/env bash
# Contre-test : la version 3 est entraînée mais jamais soumise au canari (l'étape doit être refusée)
source "$(dirname "$0")/lib.sh"
entrainer "--donnees, donnees/prets_v2.csv, --equilibrer"
