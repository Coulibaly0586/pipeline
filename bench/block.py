#!/usr/bin/env python3
"""Affiche un bloc de code d'une étape du cours, pour les scénarios du banc.

    python bench/block.py <cours> <chapitre/steps/étape.md> <langage> [n]

Le banc n'écrit aucune solution en dur : les fichiers (unités systemd,
configurations, scripts) sont copiés depuis le cours, comme le ferait un élève.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract import fenced  # noqa: E402

REPO = Path(__file__).resolve().parent.parent

if __name__ == "__main__":
    course, step, lang = sys.argv[1:4]
    index = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    blocks = [body for blang, body in fenced(REPO / "courses" / course / "chapters" / step) if blang == lang]
    if index >= len(blocks):
        sys.exit(f"{course}/{step} : pas de bloc {lang!r} numéro {index}")
    sys.stdout.buffer.write(blocks[index].encode("utf-8"))  # UTF-8 et fins de ligne Unix, partout
