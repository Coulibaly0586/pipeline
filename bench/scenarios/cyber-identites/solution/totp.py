"""Les codes à usage unique des applications d'authentification (RFC 6238)."""
import base64
import hashlib
import hmac
import struct
import sys
import time

PAS = 30          # secondes


def code(secret: bytes, pas: int, chiffres: int = 6) -> str:
    """Le code du pas de temps demandé (pas = instant // 30)."""
    h = hmac.new(secret, struct.pack(">Q", pas), hashlib.sha1).digest()
    debut = h[-1] & 0x0F                                                 # les 4 derniers bits disent où lire
    nombre = int.from_bytes(h[debut:debut + 4], "big") & 0x7FFFFFFF      # 4 octets, sans le bit de signe
    return str(nombre % 10 ** chiffres).zfill(chiffres)


def verifier(secret: bytes, saisi: str, instant: float, dernier_pas: int = -1):
    """Le pas du code accepté, à retenir pour la fois suivante ; None si le code est refusé."""
    actuel = int(instant) // PAS
    for pas in (actuel - 1, actuel, actuel + 1):                         # une horloge peut être en retard ou en avance
        if pas <= dernier_pas:
            continue
        if hmac.compare_digest(code(secret, pas).encode(), saisi.encode()):
            return pas
    return None


if __name__ == "__main__":
    print(code(base64.b32decode(sys.argv[1]), int(time.time()) // PAS))
