#!/usr/bin/env bash
# Jalon 6 : le runbook, la fiche modèle (du champion actuel) et le compte rendu
source "$(dirname "$0")/lib.sh"
cp "$S/livrables/RUNBOOK.md" "$S/livrables/compte-rendu.md" livrables/
seuil=$(sed -n 's/^seuil: *\([0-9.]*\).*/\1/p' decision.yaml)
sed -e "s/{{VERSION}}/$(champion)/" -e "s/{{SEUIL}}/${seuil/./,}/" "$S/livrables/FICHE_MODELE.md" > livrables/FICHE_MODELE.md
commit "Passation : runbook, fiche modèle, compte rendu"
