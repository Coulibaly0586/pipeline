#!/bin/sh
# Vérifie la signature de chaque ordonnance d'un dossier (lancé dans l'atelier)
faux=0
for f in "$1"/*.txt; do
  openssl pkeyutl -verify -rawin -pubin -inkey cles/medecin.pub -in "$f" -sigfile "$f.sig" > /dev/null 2>&1 || { echo "REFUSÉE : ${f##*/}"; faux=1; }
done
[ "$faux" = 0 ] && echo "toutes valides"
exit "$faux"
