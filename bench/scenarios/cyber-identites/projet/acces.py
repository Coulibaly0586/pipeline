"""Le cycle de vie des accès de la Clinique Akwaba : arrivée, départ, élévation temporaire, revue.

    acces.py arrivee  COMPTE PRENOM NOM FONCTION
    acces.py depart   COMPTE
    acces.py elever   COMPTE APPROBATEUR MINUTES MOTIF
    acces.py expirer  [INSTANT]
    acces.py revue
"""
import csv
import json
import secrets
import sys
import urllib.parse
from datetime import datetime, timedelta, timezone
from pathlib import Path

from annuaire import Annuaire, ErreurAnnuaire

JOURNAL = Path("acces/journal.jsonl")
ELEVATION = "admin-dossiers"
DUREE_MAX = 60


def refuser(raison):
    sys.exit(f"REFUSÉ : {raison}")


def maintenant():
    return datetime.now(timezone.utc).replace(microsecond=0)


def journaliser(action, compte, **suite):
    with JOURNAL.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({"date": maintenant().isoformat(), "action": action, "compte": compte, **suite}, ensure_ascii=False) + "\n")


def evenements():
    return [json.loads(x) for x in JOURNAL.read_text(encoding="utf-8").splitlines()] if JOURNAL.exists() else []


def matrice():
    with open("acces/matrice.csv", encoding="utf-8") as f:
        return {(x["fonction"], x["role"]) for x in csv.DictReader(f)}


def trouver(a, compte):
    r = a.appeler("GET", "/users?exact=true&username=" + urllib.parse.quote(compte))
    return r[0] if r else refuser(f"compte {compte} introuvable")


def roles(a, uid):
    return [r for r in a.appeler("GET", f"/users/{uid}/role-mappings/realm") if not r["name"].startswith("default-roles-")]


def arrivee(a, compte, prenom, nom, fonction):
    voulus = sorted(r for f, r in matrice() if f == fonction) or refuser(f"fonction {fonction} absente de la matrice")
    provisoire = secrets.token_urlsafe(18)
    a.appeler("POST", "/users", {
        "username": compte, "enabled": True, "firstName": prenom, "lastName": nom,
        "email": f"{compte}@clinique-akwaba.example", "emailVerified": True,
        "requiredActions": ["UPDATE_PASSWORD", "CONFIGURE_TOTP"],
        "credentials": [{"type": "password", "value": provisoire, "temporary": True}]})
    uid = trouver(a, compte)["id"]
    a.appeler("POST", f"/users/{uid}/role-mappings/realm", [a.appeler("GET", f"/roles/{r}") for r in voulus])
    journaliser("arrivee", compte, fonction=fonction, roles=voulus)
    print(f"{compte} créé, mot de passe provisoire à remettre en main propre : {provisoire}")


def depart(a, compte):
    u = trouver(a, compte)
    a.appeler("PUT", f"/users/{u['id']}", {**u, "enabled": False})     # d'abord fermer la porte
    a.appeler("POST", f"/users/{u['id']}/logout")                       # puis couper les sessions ouvertes
    retires = roles(a, u["id"])
    if retires:
        a.appeler("DELETE", f"/users/{u['id']}/role-mappings/realm", retires)
    journaliser("depart", compte, roles_retires=sorted(r["name"] for r in retires))
    print(f"{compte} désactivé, sessions coupées, rôles retirés")


def elever(a, compte, approbateur, minutes, motif):
    if compte == approbateur:
        refuser("on n'approuve pas sa propre demande")
    if not minutes.isdigit() or not 1 <= int(minutes) <= DUREE_MAX:
        refuser(f"de 1 à {DUREE_MAX} minutes")
    if len(motif.strip()) < 10:
        refuser("motif trop court")
    u, v = trouver(a, compte), trouver(a, approbateur)
    if not (u["enabled"] and v["enabled"]):
        refuser("compte désactivé")
    if not any(c["type"] in ("otp", "webauthn") for c in a.appeler("GET", f"/users/{u['id']}/credentials")):
        refuser("une deuxième preuve est obligatoire")
    if ELEVATION in [r["name"] for r in roles(a, u["id"])]:
        refuser(f"{compte} a déjà ce rôle")
    fin = maintenant() + timedelta(minutes=int(minutes))
    journaliser("elever", compte, approbateur=approbateur, jusque=fin.isoformat(), motif=motif.strip())      # noter avant de donner
    a.appeler("POST", f"/users/{u['id']}/role-mappings/realm", [a.appeler("GET", f"/roles/{ELEVATION}")])
    print(f"{compte} a {ELEVATION} jusqu'à {fin.isoformat()}")


def expirer(a, instant=None):
    limite = datetime.fromisoformat(instant) if instant else maintenant()
    en_cours = {}
    for e in evenements():
        if e["action"] == "elever":
            en_cours[e["compte"]] = datetime.fromisoformat(e["jusque"])
        elif e["action"] in ("expirer", "depart"):
            en_cours.pop(e["compte"], None)
    finis = [c for c, fin in en_cours.items() if fin <= limite]
    for compte in finis:
        u = trouver(a, compte)
        a.appeler("DELETE", f"/users/{u['id']}/role-mappings/realm", [a.appeler("GET", f"/roles/{ELEVATION}")])
        a.appeler("POST", f"/users/{u['id']}/logout")
        journaliser("expirer", compte)
    print(len(finis), "élévation(s) retirée(s)")


def revue(a):
    """Les écarts entre l'annuaire et le personnel : un compte actif sans personne présente, un rôle hors matrice."""
    with open("acces/personnel.csv", encoding="utf-8") as f:
        presents = {p["compte"]: p["fonction"] for p in csv.DictReader(f) if p["statut"] == "present"}
    permis, ecarts = matrice(), []
    for u in a.appeler("GET", "/users?max=1000"):
        if not u["enabled"]:
            continue
        compte = u["username"]
        if compte not in presents:
            ecarts.append(f"{compte},orphelin")
            continue
        ecarts += [f"{compte},{r['name']}" for r in roles(a, u["id"]) if (presents[compte], r["name"]) not in permis]
    print("\n".join(sorted(ecarts)) or "aucun écart")


if __name__ == "__main__":
    commandes = {"arrivee": (arrivee, 4, 4), "depart": (depart, 1, 1), "elever": (elever, 4, 4), "expirer": (expirer, 0, 1), "revue": (revue, 0, 0)}
    nom, suite = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    if nom not in commandes or not commandes[nom][1] <= len(suite) <= commandes[nom][2]:
        sys.exit(__doc__)
    try:
        commandes[nom][0](Annuaire(), *suite)
    except ErreurAnnuaire as e:
        sys.exit(f"ÉCHEC : {e}")
