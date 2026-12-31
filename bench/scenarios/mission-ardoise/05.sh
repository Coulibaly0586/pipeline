#!/usr/bin/env bash
# Jalon 5 : le post-mortem et le vérificateur de sauvegardes
source "$(dirname "$0")/lib.sh"
ecrire_post_mortem
mkdir -p outils
install -m 755 "$S/verifier-sauvegardes.sh" outils/verifier-sauvegardes.sh
./outils/verifier-sauvegardes.sh hors-site || true
