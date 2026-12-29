#!/usr/bin/env bash
# L'imprévu : la mise en production 2.2.0 et les clients du matin, puis l'alerte qui sonne.
# Contre-test : rien n'est encore mis à l'abri ni noté.
source "$(dirname "$0")/lib.sh"
cp "$S/prometheus/alertes-test.yml" prometheus/alertes-test.yml     # les vrais tests (après le contre-test)
run_block 03-incident/steps/01-alerte.md bash 0
attendre_egal firing 240 etat_alerte MemoNotesDisparues
