"""Jetons de connexion du site, corrigés."""
import hashlib
import hmac
import secrets
import time
from pathlib import Path

CLE = Path("cles/jetons.key").read_bytes()


def signature(corps):
    return hmac.new(CLE, corps.encode(), hashlib.sha256).hexdigest()


def creer(compte, duree=3600):
    corps = f"{compte}.{int(time.time()) + duree}.{secrets.token_hex(16)}"
    return corps + "." + signature(corps)


def verifier(jeton):
    """Rend le compte si le jeton est valable, None sinon."""
    corps, _, recue = jeton.rpartition(".")
    if not hmac.compare_digest(signature(corps).encode(), recue.encode()):
        return None
    compte, expiration, _ = corps.rsplit(".", 2)
    return compte if time.time() < int(expiration) else None
