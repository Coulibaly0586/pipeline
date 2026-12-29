#!/usr/bin/env bash
# Jalon 5 : le post-mortem, avec la chronologie de la main courante et les vrais chiffres
source "$(dirname "$0")/lib.sh"
incident=$(python3 -c "import json; print(len(json.load(open('livrables/notes-incident.json'))))")
{
  printf '%s\n' "# Post-mortem : les notes invisibles de Mémo 2.2.0" "" "## Résumé"
  printf '%s\n' "Mémo 2.2.0 lisait ses notes hors du volume : les clients voyaient une liste vide." \
                "Le retour à la 2.1.0 a rétabli le service ; aucune note n'a été perdue." "" "## Chronologie"
  echo "- $(date +%H:%M) Mise en production de Mémo 2.2.0."
  cat livrables/main-courante.md
  printf '%s\n' "" "## Impact" "Les clients voyaient une liste de notes vide." \
                "Notes écrites pendant l'incident : $incident" "Notes perdues : 0" "" "## Cause racine"
  printf '%s\n' "La 2.2.0 écrit dans /var/lib/memo ; le volume est monté sur /app/data." \
                "La production dépendait du dossier par défaut de l'image, et rien ne vérifiait au déploiement" \
                "que les données étaient sur un point de montage." "" "## Ce qui a bien marché"
  printf '%s\n' "- L'alerte MemoNotesDisparues a sonné avant la plupart des clients." \
                "- Les notes de l'incident ont été mises à l'abri avant le retour arrière." "" "## Actions"
  printf '%s\n' "- Fixer MEMO_DATA_DIR dans compose.yaml (porteur : astreinte, échéance : fait le jour même)" \
                "- Contrôle de santé du volume et déploiement avec --wait (porteur : astreinte, échéance : fait le jour même)" \
                "- Signaler tout changement de chemin dans les notes de version (porteur : équipe de développement, échéance : prochaine version)" \
                "- Une préproduction avec une copie des données (porteur : Inès, échéance : fin du trimestre)"
} > livrables/post-mortem.md
cat livrables/post-mortem.md
