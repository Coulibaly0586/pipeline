#!/usr/bin/env bash
# Contre-test : une sauvegarde sans trap laisse son dossier temporaire quand Mémo est injoignable
source "$(dirname "$0")/lib.sh"
grep -v "^trap " "$S/outils/sauvegarder.sh" > outils/sauvegarder.sh
chmod 755 outils/sauvegarder.sh
