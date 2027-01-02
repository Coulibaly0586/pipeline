#!/usr/bin/env bash
# Chapitre 1 : le labo, puis l'enquête dans le journal
source "$(dirname "$0")/lib.sh"
cp -r "$BENCH_REPO/projets/cyber-akwaba/." .            # la consigne le récupère depuis main
run_block 01-histoire/steps/01-labo.md bash 1
run_block 01-histoire/steps/02-enquete.md bash 0 | cat
mkdir -p enquete && cp "$S/faits.txt" enquete/
