#!/usr/bin/env bash
# Contre-test : une seule action épinglée par étiquette (@v7) doit faire refuser l'étape
source "$(dirname "$0")/lib.sh"
cp .github/workflows/ci.yml /tmp/ci-epingle.yml
sed -i '0,/actions\/checkout@[0-9a-f]\{40\}/s//actions\/checkout@v7/' .github/workflows/ci.yml
grep -c 'actions/checkout@v7' .github/workflows/ci.yml
