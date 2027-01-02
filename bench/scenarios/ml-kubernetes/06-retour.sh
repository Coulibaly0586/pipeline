#!/usr/bin/env bash
# Projet final, étape 3 : git revert, puis le runbook
source "$(dirname "$0")/lib.sh"
git revert --no-edit HEAD > /dev/null && git push -q
synchroniser
phase Healthy 4
cp "$P/RUNBOOK.md" RUNBOOK.md && git add RUNBOOK.md && git commit -qm "Runbook de livraison" && git push -q
synchroniser && application_saine
