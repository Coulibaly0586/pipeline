#!/usr/bin/env bash
# Contre-test : SHA256SUMS recalculé sur le fichier falsifié (l'étape doit être refusée)
source "$(dirname "$0")/lib.sh"
mkdir -p integrite && echo "ord-007.txt" > integrite/rapport.txt
cp ordonnances/SHA256SUMS reference.tmp
(cd ordonnances && sha256sum ord-*.txt > SHA256SUMS)
