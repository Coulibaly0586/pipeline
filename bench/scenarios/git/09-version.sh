#!/usr/bin/env bash
# Projet final, partie 3 : la version 1.1.0
source "$(dirname "$0")/lib.sh"
sed -i 's/^__version__ = ".*"$/__version__ = "1.1.0"/' memo.py
{
  echo "# Changements"
  echo
  echo "## 1.1.0"
  echo
  echo "- Nouvelle commande modifier : remplacer le texte d'une note."
  echo "- Nouvelle fonction derniere (Camille)."
  echo
  echo "## 1.0.1"
  echo
  echo "- Correction de supprimer avec un numéro inexistant."
} > CHANGELOG.md
git add CHANGELOG.md memo.py
git commit -qm "Version 1.1.0"
git tag -a v1.1.0 -m "Mémo 1.1.0 : modifier une note"
git push -q && git push -q origin v1.1.0
