#!/usr/bin/env bash
# Affiche les adresses ayant plus de 20 connexions refusées dans un journal
awk '$7 == "/connexion" && $9 == 401 { n[$1]++ } END { for (ip in n) if (n[ip] > 20) print ip }' "$1"
