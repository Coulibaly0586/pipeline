#!/usr/bin/env bash
# Chapitre 2 : l'export fermé, l'ordonnance restaurée, l'agenda perdu puis retrouvé
source "$(dirname "$0")/lib.sh"
E=02-proteger/steps
mv reference.tmp ordonnances/SHA256SUMS
[ "$(code http://127.0.0.1:8040/export/patients.csv)" = 200 ]          # la faille existe bien au départ
regler export_public false
[ "$(curl -s -u admin:akwaba2024 http://127.0.0.1:8040/export/patients.csv | wc -l)" -eq 1201 ]
! (cd ordonnances && sha256sum -c SHA256SUMS > /dev/null 2>&1)          # la falsification se voit
run_block $E/02-integrite.md bash 1
echo "ord-007.txt : dose 850 mg devenue 8500 mg" > integrite/rapport.txt
tar -xzf sauvegardes/ordonnances-2026-09-13.tar.gz ordonnances/ord-007.txt
for i in 0 1 2; do run_block $E/03-disponibilite.md bash $i; done
