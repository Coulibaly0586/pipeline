#!/usr/bin/env bash
# Contre-test : archiver.sh sans guillemets crée trois dossiers parasites
source "$(dirname "$0")/lib.sh"
sed 's/"\$destination"/$destination/g' "$S/outils/archiver.sh" > outils/archiver.sh
./outils/archiver.sh || true
