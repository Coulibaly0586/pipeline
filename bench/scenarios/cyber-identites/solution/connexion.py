"""Se connecter avec le flux « code d'autorisation » et PKCE, comme le fait l'application des rendez-vous."""
import base64
import hashlib
import json
import secrets
import sys
import urllib.parse
import urllib.request

from navigateur import se_connecter

SERVEUR = "http://127.0.0.1:8046/realms/akwaba/protocol/openid-connect"
CLIENT = "rendezvous"
RETOUR = "http://127.0.0.1:8048/retour"


def preparer() -> tuple[str, str, str]:
    """L'adresse de connexion, l'état attendu au retour, et le vérificateur PKCE gardé secret."""
    etat = secrets.token_urlsafe(24)
    verificateur = secrets.token_urlsafe(48)
    defi = base64.urlsafe_b64encode(hashlib.sha256(verificateur.encode()).digest()).rstrip(b"=").decode()
    demande = {"client_id": CLIENT, "response_type": "code", "scope": "openid", "redirect_uri": RETOUR,
               "state": etat, "code_challenge": defi, "code_challenge_method": "S256"}
    return SERVEUR + "/auth?" + urllib.parse.urlencode(demande), etat, verificateur


def lire_retour(adresse: str, etat: str) -> str:
    """Le code rapporté par le navigateur, si ce retour répond bien à NOTRE demande."""
    recu = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(adresse).query))
    if not secrets.compare_digest(recu.get("state", "").encode(), etat.encode()):
        raise ValueError("ce retour ne correspond pas à notre demande")
    return recu["code"]


def echanger(code: str, verificateur: str) -> dict:
    """Échange le code contre les jetons, directement avec le serveur."""
    champs = {"grant_type": "authorization_code", "client_id": CLIENT, "redirect_uri": RETOUR, "code": code}
    champs["code_verifier"] = verificateur
    with urllib.request.urlopen(SERVEUR + "/token", urllib.parse.urlencode(champs).encode(), timeout=20) as r:
        return json.load(r)


def connecter(compte: str, mot_de_passe: str, secret_totp: str | None = None) -> dict:
    adresse, etat, verificateur = preparer()
    return echanger(lire_retour(se_connecter(adresse, compte, mot_de_passe, secret_totp), etat), verificateur)


if __name__ == "__main__":
    print(json.dumps(connecter(*sys.argv[1:4]), indent=2))
