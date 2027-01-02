"""Connecte un compte du laboratoire avec ton connexion.py, puis appelle l'API. Affiche le code et la réponse.

    ./enligne python outils/appeler.py COMPTE METHODE CHEMIN [--poste NOM]

Sans --poste, l'appel va droit à l'API. Avec --poste, il passe par le proxy, avec le certificat de ce poste
(--poste aucun : par le proxy, sans certificat). Le jeton est gardé dans .jetons/ pendant sa courte vie.
"""
import base64
import json
import os
import ssl
import sys
import time
import urllib.error
import urllib.request

from connexion import connecter


def jeton(compte):
    fichier = f".jetons/{compte}"
    if os.path.exists(fichier):
        garde = open(fichier, encoding="utf-8").read()
        corps = garde.split(".")[1]
        if json.loads(base64.urlsafe_b64decode(corps + "=" * (-len(corps) % 4)))["exp"] > time.time() + 30:
            return garde
    acces = json.load(open("donnees/comptes-labo.json", encoding="utf-8"))[compte]
    neuf = connecter(compte, acces["mot_de_passe"], acces.get("totp"))["access_token"]
    os.makedirs(".jetons", mode=0o700, exist_ok=True)
    with open(os.open(fichier, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as f:
        f.write(neuf)
    return neuf


args = sys.argv[1:]
poste = args[args.index("--poste") + 1] if "--poste" in args else None
if len(args) < 3:
    sys.exit(__doc__)
compte, methode, chemin = args[:3]
entetes = {}
if compte != "personne":
    entetes["Authorization"] = "Bearer " + jeton(compte)
base, contexte = "http://api:8000", None
if poste:
    base, contexte = "https://proxy:8443", ssl.create_default_context(cafile="tls/autorite.crt")
    if poste != "aucun":
        contexte.load_cert_chain(f"tls/{poste}.crt", f"tls/{poste}.key")


def appeler():
    try:
        r = urllib.request.urlopen(urllib.request.Request(base + chemin, headers=entetes, method=methode), context=contexte, timeout=20)
        return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, " ".join(e.read().decode().split())[:200]


try:
    code, texte = appeler()
    if code == 401 and compte != "personne":      # jeton gardé d'un Keycloak recréé depuis : en demander un neuf
        os.remove(f".jetons/{compte}")
        entetes["Authorization"] = "Bearer " + jeton(compte)
        code, texte = appeler()
    print(code, texte)
except OSError as e:
    print("connexion impossible :", e)
