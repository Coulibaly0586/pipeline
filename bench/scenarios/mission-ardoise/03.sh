#!/usr/bin/env bash
# Jalon 3 : la perte mesurée (RPO), expliquée, et le message aux écoles
source "$(dirname "$0")/lib.sh"
step=03-perte/steps/01-mesurer.md
run_block $step bash 0
rpo=$(run_block $step bash 1 | grep -oE '[0-9]{2}:[0-9]{2}:[0-9]{2}' | head -n 1)
d=$(derniere_recuperee); s=$(segment_manquant)
cat > livrables/perte.md <<EOF
# Ce qui est perdu

- Dernière écriture avant l'incendie : $(derniere_ecriture) (journal de l'hébergeur).
- Dernière note récupérée : hier, $d UTC.
- RPO réel : ${rpo:0:2} h ${rpo:3:2} min ${rpo:6:2} s.

## Pourquoi
La reprise s'est arrêtée avant le segment $s, absent du bucket (échec rclone à 11:58 UTC, sans nouvelle tentative).
Pour perdre moins : vérifier chaque jour la continuité des archives WAL.
EOF
ecrire_message
