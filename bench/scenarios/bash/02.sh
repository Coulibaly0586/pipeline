#!/usr/bin/env bash
# Chapitre 2 : ajouter.sh et verifier.sh (les dossiers parasites du contre-test retirés)
source "$(dirname "$0")/lib.sh"
rm -rf archives du jour
outil archiver.sh ajouter.sh verifier.sh
