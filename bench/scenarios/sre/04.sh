#!/usr/bin/env bash
# Chapitre 4 : une panne en arrière-plan, l'incident déclaré, atténué, communiqué et clos
source "$(dirname "$0")/lib.sh"
heure() { date -u +%H:%M; }
step=04-incident/steps/01-declarer.md
n=$(compte_notif MemoErreurs firing)
run_block $step bash 0
attendre_notif MemoErreurs firing "$n"
mkdir -p incident
cat > incident/journal.md <<EOF
# Incident : Mémo renvoie des erreurs

Gravité : SEV1
Commandant : Banc d'essai
Scribe : Banc d'essai
Début : $(date -u '+%Y-%m-%d %H:%M') UTC

## Chronologie

- $(heure) Alerte MemoErreurs reçue par l'astreinte.
- $(heure) Incident déclaré, SEV1.
EOF

step=04-incident/steps/02-mener.md
echo "- $(heure) Hypothèse : changement récent. Le mode chaos est actif." >> incident/journal.md
n=$(compte_notif MemoErreurs resolved)
run_block $step bash 0
echo "- $(heure) Action : mode chaos désactivé (fiche memo-erreurs, remédiation 1)." >> incident/journal.md
block $step markdown 0 > incident/etat.md
attendre_notif MemoErreurs resolved "$n" 240
echo "- $(heure) Alerte MemoErreurs résolue : incident clos." >> incident/journal.md
run_block $step bash 1
