"""Les comptes de la clinique, avec Argon2id.

    printf '%s' 'mot de passe' | ./labo python comptes.py creer    COMPTE FICHIER.json
    printf '%s' 'mot de passe' | ./labo python comptes.py verifier COMPTE FICHIER.json
"""
import json
import sys
from pathlib import Path

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

# Le minimum conseillé par l'OWASP : 19 Mio de mémoire, 2 passages, 1 fil
argon = PasswordHasher(time_cost=2, memory_cost=19456, parallelism=1)
CONNUS = set(Path("fuite/mots.txt").read_text().split())


def refus(mot: str) -> str | None:
    """Pourquoi refuser ce mot de passe, ou None s'il convient."""
    if len(mot) < 14:
        return "trop court"
    if mot.lower().rstrip("0123456789") in CONNUS:
        return "trop connu"
    return None


action, compte, fichier = sys.argv[1], sys.argv[2], Path(sys.argv[3])
mot = sys.stdin.read()
comptes = json.loads(fichier.read_text()) if fichier.exists() else {}
if action == "creer":
    if raison := refus(mot):
        sys.exit(f"REFUSÉ : {raison}")
    comptes[compte] = argon.hash(mot)
    fichier.write_text(json.dumps(comptes, indent=1))
    print("compte créé")
else:
    try:
        argon.verify(comptes[compte], mot)
        print("bienvenue")
    except (KeyError, VerifyMismatchError):
        sys.exit("REFUSÉ : compte ou mot de passe incorrect")
