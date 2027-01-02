#!/usr/bin/env bash
# Projet final : la conception, le programme, la vie des clés
source "$(dirname "$0")/lib.sh"
cp "$P/menaces.csv" "$P/conception.md" "$P/cles.csv" "$P/procedure.md" echange/
cp "$P/echange.py" . && cp "$P/gitignore" .gitignore
