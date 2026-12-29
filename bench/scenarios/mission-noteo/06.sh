#!/usr/bin/env bash
# Jalon 6 : le README d'exploitation, et le compte rendu avec les vrais chiffres
source "$(dirname "$0")/lib.sh"
cp "$S/README-exploitation.md" livrables/README-exploitation.md
notes=$(curl -s http://127.0.0.1:8095/notes | python3 -c "import json, sys; print(len(json.load(sys.stdin)))")
erreurs=$(grep -cv '^200$' livrables/mesure-mise-a-jour.txt || true)
sed -e "s/NOTES/$notes/" -e "s/ERREURS/$erreurs/" "$S/compte-rendu.md" > livrables/compte-rendu.md
