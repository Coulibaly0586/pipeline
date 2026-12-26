#!/usr/bin/env bash
# Chapitre 5 : kube-bench, puis trois recommandations prises dans le rapport réel
source "$(dirname "$0")/lib.sh"
run_block 05-audit-cis/steps/01-kube-bench.md bash 0
# Les numéros varient selon les versions : on prend, comme l'élève, ceux de ce rapport
{
  echo "# Audit CIS du cluster secu : priorités"
  echo
  grep -oE "^\[(FAIL|WARN)\] [0-9]+(\.[0-9]+)+" cis.txt | head -n 3 | while read -r _ id; do
    echo "- $id à examiner : recommandation relevée par kube-bench sur ce cluster de laboratoire."
  done
} > priorites.md
cat priorites.md
