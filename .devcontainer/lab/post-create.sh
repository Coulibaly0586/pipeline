#!/usr/bin/env bash
# Préparation du lab Codespaces, une fois, à la création du codespace.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"

# Python 3 (absent de l'image de base) pour la CLI, et tree, utilisé dans les cours
sudo apt-get update -qq
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq python3 tree > /dev/null

# La CLI pipeline (un seul fichier Python, sans dépendance), depuis ce dépôt
sudo install -m 755 "$here/../../cli/pipeline.py" /usr/local/bin/pipeline

# Le mode d'emploi à chaque nouveau terminal
grep -q "bienvenue.txt" ~/.bashrc || echo "cat '$here/bienvenue.txt'" >> ~/.bashrc
