#!/usr/bin/env bash
# Classe des vulnérabilités : P1 exploitée et exposée, P2 l'une des deux avec un CVSS d'au moins 7, P3 le reste
awk -F, 'NR == 1 { print "id,priorite"; next }
{
  if ($5 == "oui" && $6 == "oui") p = "P1"
  else if (($5 == "oui" || $6 == "oui") && $4 >= 7) p = "P2"
  else p = "P3"
  print $1 "," p
}' "$1"
