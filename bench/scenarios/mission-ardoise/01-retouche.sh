#!/usr/bin/env bash
# Contre-test : « corriger » le LISEZMOI dans le bucket (la seule copie ne doit pas changer)
source "$(dirname "$0")/lib.sh"
cp hors-site/LISEZMOI.txt /tmp/ardoise-LISEZMOI.txt
echo "Correction : PostgreSQL 17, pas 16." >> hors-site/LISEZMOI.txt
