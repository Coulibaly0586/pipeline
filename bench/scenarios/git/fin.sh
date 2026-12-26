#!/usr/bin/env bash
# Fin du parcours : rien à faire. Le plan revérifie TOUS les chapitres sur l'état final :
# une étape validée ne doit pas redevenir rouge parce que l'élève a continué le cours.
source "$(dirname "$0")/lib.sh"
git status --short
