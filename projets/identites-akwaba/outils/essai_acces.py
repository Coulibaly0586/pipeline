"""Essaie acces.py sur de vrais comptes de l'annuaire, puis remet l'annuaire dans son état de départ.

    ./enligne python outils/essai_acces.py DOSSIER arrivee|depart|elever|expirer|revue

DOSSIER contient une copie de acces.py et un dossier acces/ : ton propre journal n'est pas touché.
"""
import secrets
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

from annuaire import Annuaire

import connexion

dossier, epreuve = Path(sys.argv[1]), sys.argv[2]
(dossier / "acces").mkdir(exist_ok=True)
(dossier / "acces/matrice.csv").write_text("fonction,role\nmedecin,medecin\naccueil,accueil\npharmacien,pharmacien\n", encoding="utf-8")
(dossier / "acces/personnel.csv").write_text("compte,nom,fonction,statut\nawa,Awa,medecin,present\nkoffi,Koffi,accueil,present\nserge,Serge,pharmacien,present\nmariam,Mariam,informatique,present\n", encoding="utf-8")
a, essai = Annuaire(), "essai-" + secrets.token_hex(3)


def lancer(*args):
    r = subprocess.run([sys.executable, "acces.py", *args], cwd=dossier, capture_output=True, text=True)
    if r.returncode and "REFUSÉ" not in r.stderr:
        print(r.stderr.strip()[-400:], file=sys.stderr)
    return r.returncode == 0, r.stdout


def compte(nom):
    r = a.appeler("GET", "/users?exact=true&username=" + nom)
    return r[0] if r else None


def roles(nom):
    return sorted(r["name"] for r in a.appeler("GET", f"/users/{compte(nom)['id']}/role-mappings/realm") if not r["name"].startswith("default-roles-"))


def creer(mot):
    a.appeler("POST", "/users", {"username": essai, "enabled": True, "firstName": "Essai", "lastName": "Essai", "email": essai + "@clinique-akwaba.example",
                                 "emailVerified": True, "credentials": [{"type": "password", "value": mot, "temporary": False}]})
    a.appeler("POST", f"/users/{compte(essai)['id']}/role-mappings/realm", [a.appeler("GET", "/roles/accueil")])


def arrivee():
    lancer("arrivee", essai, "Essai", "Essai", "accueil")
    u = compte(essai)
    if not u:
        return "compte absent"
    inconnue = lancer("arrivee", essai + "-b", "Essai", "Essai", "jardinier")[0] or compte(essai + "-b")
    return f"roles={','.join(roles(essai))} actions={','.join(sorted(u.get('requiredActions', [])))} fonction inconnue={'acceptée' if inconnue else 'refusée'}"


def depart():
    mot = secrets.token_urlsafe(18)
    creer(mot)
    session = connexion.connecter(essai, mot)
    lancer("depart", essai)
    champs = {"grant_type": "refresh_token", "client_id": connexion.CLIENT, "refresh_token": session["refresh_token"]}
    try:
        urllib.request.urlopen(connexion.SERVEUR + "/token", urllib.parse.urlencode(champs).encode(), timeout=20)
        ouverte = True
    except urllib.error.HTTPError:
        ouverte = False
    sessions = a.appeler("GET", f"/users/{compte(essai)['id']}/sessions")
    return f"compte {'actif' if compte(essai)['enabled'] else 'désactivé'}, {len(roles(essai))} rôle, session {'ouverte' if ouverte or sessions else 'coupée'}"


def elever():
    motif = "ticket 118 : dossier en double à supprimer"
    refus = [("soi-même", ("awa", "awa", "10", motif)), ("90 minutes", ("awa", "mariam", "90", motif)), ("sans motif", ("awa", "mariam", "10", "")),
             ("sans deuxième preuve", ("koffi", "mariam", "10", motif))]
    passes = [nom for nom, args in refus if lancer("elever", *args)[0] or "admin-dossiers" in roles(args[0])]
    if passes:
        return "accepté à tort : " + ", ".join(passes)
    lancer("elever", "awa", "mariam", "10", motif)
    return "4 refus, puis " + ("élevée" if "admin-dossiers" in roles("awa") else "non élevée")


def expirer():
    lancer("elever", "awa", "mariam", "10", "ticket 118 : dossier en double à supprimer")
    suite = ["admin-dossiers" in roles("awa")]
    lancer("expirer")
    suite.append("admin-dossiers" in roles("awa"))
    lancer("expirer", (datetime.now(timezone.utc) + timedelta(minutes=11)).replace(microsecond=0).isoformat())
    suite.append("admin-dossiers" in roles("awa"))
    return " ".join("oui" if x else "non" for x in suite) + " medecin=" + ("gardé" if "medecin" in roles("awa") else "perdu")


def revue():
    creer(secrets.token_urlsafe(18))
    lignes = set(lancer("revue")[1].split())
    attendu = {f"{essai},orphelin", "mariam,admin-dossiers"}
    return "juste" if lignes == attendu else f"manquent {sorted(attendu - lignes)}, en trop {sorted(lignes - attendu)}"


try:
    if "admin-dossiers" in roles("awa"):
        sys.exit("awa a déjà admin-dossiers : retire-le d'abord (acces.py expirer)")
    print({"arrivee": arrivee, "depart": depart, "elever": elever, "expirer": expirer, "revue": revue}[epreuve]())
finally:
    for nom in (essai, essai + "-b"):
        if compte(nom):
            a.appeler("DELETE", f"/users/{compte(nom)['id']}")
    for nom in ("awa", "koffi"):
        if "admin-dossiers" in roles(nom):
            a.appeler("DELETE", f"/users/{compte(nom)['id']}/role-mappings/realm", [a.appeler("GET", "/roles/admin-dossiers")])
