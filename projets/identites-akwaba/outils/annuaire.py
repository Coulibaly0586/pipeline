"""L'API d'administration de Keycloak, avec le compte de service « gestion-acces ».

    from annuaire import Annuaire
    a = Annuaire()
    a.appeler("GET", "/users?username=awa&exact=true")      # le JSON de la réponse
    a.appeler("POST", "/users", {"username": "…"})          # None si la réponse est vide

Une réponse d'erreur lève ErreurAnnuaire.
"""
import json
import os
import urllib.error
import urllib.parse
import urllib.request

BASE = "http://127.0.0.1:8046"


class ErreurAnnuaire(Exception):
    pass


class Annuaire:
    def __init__(self, domaine="akwaba"):
        self.racine = f"{BASE}/admin/realms/{domaine}"
        champs = {"grant_type": "client_credentials", "client_id": "gestion-acces", "client_secret": os.environ.get("SECRET_GESTION", "labo-gestion-acces")}
        self.jeton = self._envoyer("POST", f"{BASE}/realms/{domaine}/protocol/openid-connect/token", urllib.parse.urlencode(champs).encode(), {})["access_token"]

    def _envoyer(self, methode, adresse, corps, entetes):
        try:
            texte = urllib.request.urlopen(urllib.request.Request(adresse, corps, entetes, method=methode), timeout=20).read()
        except urllib.error.HTTPError as e:
            raise ErreurAnnuaire(f"{methode} {adresse} : {e.code} {e.read().decode(errors='replace')[:200]}") from None
        return json.loads(texte) if texte else None

    def appeler(self, methode, chemin, corps=None):
        entetes = {"Authorization": "Bearer " + self.jeton, "Content-Type": "application/json"}
        return self._envoyer(methode, self.racine + chemin, None if corps is None else json.dumps(corps).encode(), entetes)
