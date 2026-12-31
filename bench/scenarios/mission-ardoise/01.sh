#!/usr/bin/env bash
# Jalon 1 : le bucket récupéré, la main courante, la vérification de chaque sauvegarde, l'inventaire
source "$(dirname "$0")/lib.sh"
# La consigne clone le dépôt depuis GitHub ; le banc utilise le générateur de la branche testée
bash "$BENCH_REPO/projets/ardoise-hors-site/recuperer.sh"
mkdir -p livrables
printf -- "- %s Début de l'intervention : reprise depuis le bucket hors site.\n- %s Bucket récupéré : %s fichiers.\n" "$(date +%H:%M)" "$(date +%H:%M)" "$(find hors-site -type f | wc -l)" > livrables/main-courante.md
run_block 01-inventaire/steps/02-verifier.md bash 1
v=$(tar -xzOf hors-site/base/base.tar.gz PG_VERSION)
cat > livrables/inventaire.md <<EOF
# Inventaire du bucket

| Sauvegarde | Vérifié | Verdict |
|---|---|---|
| quotidien/$(dump_utilisable) | sha256 OK, relu en entier | utilisable |
| quotidien/$(dump_tronque) | sha256 OK, relecture : fin de fichier inattendue | inutilisable : tronqué |
| base/base.tar.gz | sha256 OK, PG_VERSION = $v | utilisable |
| wal/ | $(segment_manquant) manquant | incomplet |

Version à installer : PostgreSQL $v (et non 16, comme le dit le LISEZMOI).
EOF
