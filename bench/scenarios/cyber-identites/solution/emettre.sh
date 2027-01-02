#!/bin/sh
# Émet un certificat SSH de courte durée : ./labo sh emettre.sh COMPTE PRINCIPAL MINUTES "MOTIF"
set -eu
compte=$1 principal=$2 minutes=$3 motif=$4
case $compte in *[!a-z0-9-]*|'') echo "REFUSÉ : nom de compte invalide" >&2; exit 1;; esac
case $minutes in *[!0-9]*|'') echo "REFUSÉ : durée invalide" >&2; exit 1;; esac

max=$(awk -F, -v c="$compte" -v p="$principal" 'NR > 1 && $1 == c && $2 == p { print $3 }' donnees/eligibles.csv)
[ -n "$max" ] || { echo "REFUSÉ : $compte n'est pas éligible à $principal" >&2; exit 1; }
[ "$minutes" -ge 1 ] && [ "$minutes" -le "$max" ] || { echo "REFUSÉ : de 1 à $max minutes" >&2; exit 1; }
[ -n "$motif" ] || { echo "REFUSÉ : un motif est obligatoire" >&2; exit 1; }

autorite=$(mktemp); trap 'rm -f "$autorite"' EXIT      # une copie que ssh-keygen accepte, effacée à la fin
cat ssh/autorite > "$autorite"
numero=$(date +%s)
ssh-keygen -q -s "$autorite" -I "$compte" -n "$principal" -V "-1m:+${minutes}m" -z "$numero" "ssh/$compte.pub"
[ -s ssh/emissions.csv ] || echo "numero,date,compte,principal,minutes,motif" > ssh/emissions.csv
printf '%s,%s,%s,%s,%s,"%s"\n' "$numero" "$(date -u +%FT%TZ)" "$compte" "$principal" "$minutes" "$(printf %s "$motif" | tr '"\n' "' ")" >> ssh/emissions.csv
echo "certificat $numero : $compte devient $principal pendant $minutes minutes"
