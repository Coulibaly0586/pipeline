"""Fabrique un vrai jeton et huit faux, puis demande à ton jeton.py ce qu'il en pense.

    ./labo python outils/faux_jetons.py
"""
import base64
import hashlib
import hmac
import json
import time

import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from jeton import verifier

b64 = lambda o: base64.urlsafe_b64encode(o).rstrip(b"=").decode()
privee, voleur = (rsa.generate_private_key(public_exponent=65537, key_size=2048) for _ in range(2))
publique = privee.public_key()
t = int(time.time())
BON = {"iss": "http://127.0.0.1:8046/realms/akwaba", "aud": "api-dossiers", "sub": "awa", "iat": t, "exp": t + 300}


def signe(contenu, cle=privee):
    return jwt.encode(contenu, jwt.Key.load(cle, "RS256"), algorithm="RS256")


def a_la_main(entete, signature):
    debut = b64(json.dumps(entete).encode()) + "." + b64(json.dumps(BON).encode())
    return debut + "." + signature(debut.encode())


pem = publique.public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)
debut, corps, fin = signe(BON).split(".")
JETONS = {
    "authentique": signe(BON),
    "expire": signe({**BON, "iat": t - 7200, "exp": t - 3600}),
    "autre-audience": signe({**BON, "aud": "rendezvous"}),
    "autre-emetteur": signe({**BON, "iss": "http://127.0.0.1:8046/realms/essai"}),
    "sans-echeance": signe({k: v for k, v in BON.items() if k != "exp"}),
    "autre-signature": signe(BON, voleur),
    "contenu-change": ".".join((debut, b64(json.dumps({**BON, "sub": "mariam"}).encode()), fin)),
    "sans-algorithme": a_la_main({"alg": "none", "typ": "JWT"}, lambda m: ""),
    "cle-publique-en-hmac": a_la_main({"alg": "HS256", "typ": "JWT"}, lambda m: b64(hmac.new(pem, m, hashlib.sha256).digest())),
}
for nom, jeton in JETONS.items():
    try:
        r = verifier(jeton, jwt.Key.load(publique, "RS256"))
        print(f"{nom:22}", "accepté" if r else "refusé")
    except Exception as e:
        print(f"{nom:22}", "refusé", f"({type(e).__name__})")
