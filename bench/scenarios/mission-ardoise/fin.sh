#!/usr/bin/env bash
# Fin de la mission : le post-mortem remis en état, puis tout est revérifié sur l'état final
source "$(dirname "$0")/lib.sh"
ecrire_post_mortem
q "SELECT count(*) FROM notes"
