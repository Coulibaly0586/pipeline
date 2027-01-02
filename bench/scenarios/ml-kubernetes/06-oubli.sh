#!/usr/bin/env bash
# Contre-test : la version 3 livrée par Git et refusée, mais personne ne remet Git d'accord (l'étape doit être refusée)
source "$(dirname "$0")/lib.sh"
version 3 && git commit -qam "Livrer le modèle v3" && git push -q
synchroniser
phase Degraded 3
