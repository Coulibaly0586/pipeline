#!/usr/bin/env bash
# Chapitre 4 : l'enveloppe pour Lagune et les ordonnances signées
source "$(dirname "$0")/lib.sh"
E=04-asymetrique/steps
run_block $E/01-enveloppe.md bash 0
solution envelopper.py $E/01-enveloppe.md python 0
run_block $E/01-enveloppe.md bash 1
run_block $E/02-signature.md bash 0
cp "$S/verifier-signatures.sh" .
run_block $E/02-signature.md bash 1
