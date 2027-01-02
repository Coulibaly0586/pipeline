"""Vérifier un jeton d'accès avant de croire ce qu'il contient."""
import os

import jwt

EMETTEUR = "http://127.0.0.1:8046/realms/akwaba"
_cles = jwt.PyJWKClient(os.environ.get("CLES", EMETTEUR + "/protocol/openid-connect/certs"))


def verifier(jeton: str, cle=None) -> dict:
    """Le contenu du jeton ; une exception s'il ne doit pas être accepté ici."""
    cle = cle or _cles.get_signing_key_from_jwt(jeton)      # la clé publique annoncée par Keycloak
    return jwt.decode(jeton, cle, algorithms=["RS256"],
                      issuer=EMETTEUR, audience="api-dossiers",
                      options={"require": ["exp", "iat", "sub"]})
