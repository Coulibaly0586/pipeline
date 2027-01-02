"""Affiche l'empreinte scrypt d'un mot de passe, à mettre dans config.json (mot_de_passe_hash).

    python3 outils/hacher.py        le mot de passe est demandé, sans s'afficher
"""

import getpass
import hashlib
import secrets
import sys

mot = getpass.getpass("Nouveau mot de passe : ") if sys.stdin.isatty() else sys.stdin.readline().rstrip("\r\n")
if len(mot) < 14:
    sys.exit("Trop court : 14 caractères au moins (une phrase de quelques mots convient très bien).")
sel = secrets.token_bytes(16)
print(f"scrypt${sel.hex()}${hashlib.scrypt(mot.encode(), salt=sel, n=2**14, r=8, p=1).hex()}")
