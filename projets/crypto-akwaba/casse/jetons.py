"""Jetons de connexion du site. Code VOLONTAIREMENT dangereux : à corriger au chapitre 6."""
import hashlib
import random
import time

CLE = "akwaba-secret-2024"


def identifiant():
    return "".join(random.choice("0123456789abcdef") for _ in range(8))


def creer(compte, duree=3600):
    corps = f"{compte}.{int(time.time()) + duree}.{identifiant()}"
    return corps + "." + hashlib.md5((CLE + corps).encode()).hexdigest()


def verifier(jeton):
    """Rend le compte si le jeton est valable, None sinon."""
    corps, _, signature = jeton.rpartition(".")
    if signature == hashlib.md5((CLE + corps).encode()).hexdigest():
        return corps.split(".")[0]
    return None
