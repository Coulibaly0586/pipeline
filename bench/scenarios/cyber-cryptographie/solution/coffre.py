"""Chiffre et déchiffre un fichier avec AES-256-GCM.

    ./labo python coffre.py chiffrer   CLAIR COFFRE
    ./labo python coffre.py dechiffrer COFFRE CLAIR
"""
import secrets
import sys
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

CONTEXTE = b"clinique-akwaba/coffre/v1"      # non secret, mais authentifié : lie le fichier à son usage
aes = AESGCM(Path("cles/coffre.key").read_bytes())


def chiffrer(clair: bytes) -> bytes:
    nonce = secrets.token_bytes(12)
    return nonce + aes.encrypt(nonce, clair, CONTEXTE)


def dechiffrer(coffre: bytes) -> bytes:
    nonce, chiffre = coffre[:12], coffre[12:]
    return aes.decrypt(nonce, chiffre, CONTEXTE)


action, source, cible = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
try:
    cible.write_bytes({"chiffrer": chiffrer, "dechiffrer": dechiffrer}[action](source.read_bytes()))
except InvalidTag:
    sys.exit("REFUSÉ : mauvaise clé, ou fichier modifié")
