#!/usr/bin/env bash
# Jalon 4 : restaurer.sh, rejoué dans un projet neuf et chronométré, et la procédure
source "$(dirname "$0")/lib.sh"
ecrire_message                                          # le contre-test précédent l'a abîmé
sed -i 's#"127.0.0.1:5440:5432"#"127.0.0.1:${PORT:-5440}:5432"#' compose.yaml
step=04-procedure/steps/01-script.md
block $step bash 0 > restaurer.sh
chmod +x restaurer.sh
run_block $step bash 1
duree=$(grep -oE 'en [0-9]+ s' livrables/essai.log)
cat > livrables/procedure.md <<EOF
# Restaurer la base d'Ardoise

## Prérequis
Une machine avec Docker, le bucket ardoise-sauvegardes copié dans hors-site/, PostgreSQL 17 (version de la sauvegarde de base).

## Restaurer
Dans le dossier du projet : ./restaurer.sh ardoise 5440 (sur un serveur neuf), ou ./restaurer.sh essai 5441 pour un exercice.

## Vérifier
Sortie de récupération, nombre de notes par école, note la plus récente, connexion de ardoise_app, mot de passe changé.

## Durées
- RTO technique (restaurer.sh, mesuré) : ${duree#en }.
- RTO réel de l'incident : 19 h, de l'incendie à la base vérifiée.
EOF
