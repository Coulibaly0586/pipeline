#!/usr/bin/env bash
# Contre-test : un découpage sans graine, deux entraînements ne donnent plus le même modèle
source "$(dirname "$0")/lib.sh"
sed -i 's/, random_state=args.graine)/)/' entrainement/entrainer.py
grep -q 'stratify=y)' entrainement/entrainer.py
