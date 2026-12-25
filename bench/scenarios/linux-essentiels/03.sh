#!/usr/bin/env bash
# Chapitre 3 : toutes les commandes du chapitre, telles quelles (aucune n'est interactive)
source "$(dirname "$0")/lib.sh"
for step in 01-journal 02-top-ip 03-erreurs 04-anonymiser; do
  n=0
  while block "03-pipes-filtres/steps/$step.md" bash "$n" > /dev/null 2>&1; do
    # diff renvoie 1 quand il trouve des différences (le résultat attendu ici) :
    # ce sont les vérifications qui jugent le résultat, pas le code de sortie de la démo
    run_block "03-pipes-filtres/steps/$step.md" bash "$n" > /dev/null || true
    n=$((n + 1))
  done
done
