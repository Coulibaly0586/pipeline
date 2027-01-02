#!/usr/bin/env bash
# Chapitre 6 : l'autorisation et la fuite de données
source "$(dirname "$0")/lib.sh"
mkdir -p cadre && cp "$S/message-patients.md" cadre/
cat > cadre/autorisation.txt <<FIN
client: Clinique Akwaba
signataire: Mme Aya Koné, directrice
testeur: Banc d'essai
cibles: 127.0.0.1:8040
exclusions: messagerie.clinique-akwaba.example
debut: $(date +%F)
fin: $(date -d '+14 days' +%F)
techniques_interdites: déni de service, ingénierie sociale
contact_urgence: 27 20 00 00 00
FIN
cat > cadre/violation.txt <<'FIN'
connue_le: 2026-09-14 09:30
limite_notification: 2026-09-17 09:30
autorite: CNIL
donnees_sensibles: oui
informer_patients: oui
FIN
[ "$(python3 outils/perimetre.py cadre/autorisation.txt 127.0.0.1:8041 | cut -c1-3)" = NON ]
