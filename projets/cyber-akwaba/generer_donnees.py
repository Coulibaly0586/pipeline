"""A produit les fichiers du labo (graine fixe) : tu n'as pas à le lancer. Personnes, adresses et courriels sont inventés."""

import csv
import datetime as dt
import hashlib
import io
import json
import random
import tarfile
from pathlib import Path

ICI, R = Path(__file__).parent, random.Random(2026)


def ecrire(chemin: str, texte: str) -> None:
    f = ICI / chemin
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(texte, encoding="utf-8", newline="\n")


def tableau(lignes: list) -> str:
    s = io.StringIO()
    csv.writer(s, lineterminator="\n").writerows(lignes)
    return s.getvalue()


# --- les patients et l'agenda
prenoms = "Awa Koffi Mariam Yao Fatou Ange Issouf Adjoua Serge Aminata Jean Rokia Didier Salimata Marc Nadia".split()
motifs = ["diabète", "hypertension", "grossesse", "paludisme", "asthme", "contrôle annuel", "fracture", "VIH"]
patients = [["id", "prenom", "initiale", "telephone", "motif"]] + [
    [f"P{i:04d}", R.choice(prenoms), R.choice("ABCDGKMNOSTY"), f"07 00 00 {R.randrange(100):02d} {R.randrange(100):02d}", R.choice(motifs)]
    for i in range(1, 1201)
]
ecrire("donnees/patients.csv", tableau(patients))
taille_export = (ICI / "donnees/patients.csv").stat().st_size
agenda = [{"heure": f"{8 + i // 4:02d}:{15 * (i % 4):02d}", "patient": f"P{R.randrange(1, 1201):04d}"} for i in range(36)]
ecrire("donnees/rendezvous.json", json.dumps(agenda, indent=1) + "\n")

# --- le journal du site, la nuit de l'intrusion
t0, journal = dt.datetime(2026, 9, 14, 0, 0, 0), []


def noter(quand, ip, methode, chemin, code, taille, agent):
    journal.append((quand, f'{ip} - - [{quand:%d/Sep/%Y:%H:%M:%S} +0000] "{methode} {chemin} HTTP/1.1" {code} {taille} "-" "{agent}"'))


navigateurs = ["Mozilla/5.0 (Windows NT 10.0; Win64; x64) Firefox/142.0", "Mozilla/5.0 (Linux; Android 15) Chrome/140.0 Mobile", "Mozilla/5.0 (iPhone; CPU iPhone OS 18_6 like Mac OS X) Safari/604.1"]
for _ in range(900):
    q = t0 + dt.timedelta(seconds=int(R.triangular(0, 43199, 36000)))
    chemin, code, taille = R.choices([("/", 200, 69), ("/rendezvous", 200, 42), ("/favicon.ico", 404, 27)], [5, 4, 1])[0]
    noter(q, f"198.51.100.{R.randrange(2, 250)}", "GET", chemin, code, taille, R.choice(navigateurs))
# l'accueil se trompe de mot de passe le matin : un échec n'est pas une attaque
for minute, code in ((2, 401), (3, 401), (4, 200)):
    noter(t0 + dt.timedelta(hours=7, minutes=minute), "192.0.2.10", "POST", "/connexion", code, 30, navigateurs[0])
noter(t0 + dt.timedelta(hours=7, minutes=9), "192.0.2.10", "GET", "/export/patients.csv", 200, taille_export, navigateurs[0])
pirate, q = "203.0.113.77", t0 + dt.timedelta(hours=2, minutes=11, seconds=5)
for chemin in ("/", "/robots.txt", "/.env", "/wp-login.php", "/phpmyadmin/", "/admin", "/backup.zip", "/.git/config", "/server-status", "/api/v1/users", "/connexion"):
    noter(q, pirate, "GET", chemin, 200 if chemin == "/" else 404, 69 if chemin == "/" else 27, "Mozilla/5.0 zgrab/0.x")
    q += dt.timedelta(seconds=1)
q += dt.timedelta(minutes=6)
for _ in range(212):
    noter(q, pirate, "POST", "/connexion", 401, 27, "python-requests/2.32")
    q += dt.timedelta(seconds=R.choice([4, 5, 6]))
noter(q, pirate, "POST", "/connexion", 200, 30, "python-requests/2.32")
noter(q + dt.timedelta(seconds=52), pirate, "GET", "/export/patients.csv", 200, taille_export, "python-requests/2.32")
ecrire("journaux/acces.log", "\n".join(l for _, l in sorted(journal, key=lambda x: x[0])) + "\n")

# --- les ordonnances : une a été modifiée après le calcul des empreintes
medicaments = [("Amoxicilline", "500 mg", "3 fois par jour"), ("Paracétamol", "1 g", "toutes les 6 heures"), ("Metformine", "850 mg", "2 fois par jour"), ("Amlodipine", "5 mg", "1 fois par jour")]
ordonnances = {}
for i in range(1, 13):
    nom, dose, rythme = R.choice(medicaments)
    ordonnances[f"ord-{i:03d}.txt"] = f"Clinique Akwaba - ordonnance {i:03d}\nPatient : P{R.randrange(1, 1201):04d}\nMédicament : {nom}\nDose : {dose}\nRythme : {rythme}\n"
ordonnances["ord-007.txt"] = "Clinique Akwaba - ordonnance 007\nPatient : P0731\nMédicament : Metformine\nDose : 850 mg\nRythme : 2 fois par jour\n"
ecrire("ordonnances/SHA256SUMS", "".join(f"{hashlib.sha256(t.encode()).hexdigest()}  {n}\n" for n, t in ordonnances.items()))
(ICI / "sauvegardes").mkdir(exist_ok=True)
import gzip  # noqa: E402

brut = io.BytesIO()
with tarfile.open(fileobj=brut, mode="w") as archive:
    for n, t in ordonnances.items():
        info = tarfile.TarInfo(f"ordonnances/{n}")
        info.size, info.mtime, info.mode = len(t.encode()), 1789257600, 0o644
        archive.addfile(info, io.BytesIO(t.encode()))
(ICI / "sauvegardes/ordonnances-2026-09-13.tar.gz").write_bytes(gzip.compress(brut.getvalue(), mtime=0))
ordonnances["ord-007.txt"] = ordonnances["ord-007.txt"].replace("850 mg", "8500 mg")
for n, t in ordonnances.items():
    ecrire(f"ordonnances/{n}", t)


# --- les courriels
def courriel(numero, de, objet, corps, spf, dkim, dmarc, extra=""):
    ecrire(f"courriels/{numero}.eml", f"""Return-Path: <{de.split('<')[-1].rstrip('>')}>
Authentication-Results: mx.clinique-akwaba.example; spf={spf}; dkim={dkim}; dmarc={dmarc}
From: {de}
To: accueil@clinique-akwaba.example
{extra}Subject: {objet}
Date: Mon, 14 Sep 2026 {7 + numero:02d}:12:00 +0000
MIME-Version: 1.0
Content-Type: text/plain; charset=utf-8

{corps}
""")


courriel(1, "Laboratoire Lagune <resultats@labo-lagune.example>", "Résultats disponibles, dossier P0412",
         "Bonjour,\n\nLes résultats du dossier P0412 sont disponibles dans votre espace habituel.\nConnectez-vous comme d'habitude, depuis votre favori.\n\nLe laboratoire Lagune", "pass", "pass", "pass")
courriel(2, "Support informatique <support@akwaba-clinique.example>", "URGENT : votre messagerie sera fermée dans 2 heures",
         "Votre mot de passe expire aujourd'hui.\nPour garder votre messagerie, confirmez votre mot de passe actuel ici :\nhttps://akwaba-clinique.example/confirmer?id=8841\n\nSans réponse sous 2 heures, votre compte sera supprimé.\nLe support", "pass", "pass", "pass")
courriel(3, "Dr Kouassi, directeur <dr.kouassi.direction@courrier-gratuit.example>", "Confidentiel",
         "Bonjour,\n\nJe suis en réunion et injoignable par téléphone. J'ai besoin que vous régliez\nun fournisseur ce matin : 4 850 000 FCFA. N'en parlez à personne, c'est confidentiel.\nRépondez-moi ici et je vous envoie le compte.\n\nDr Kouassi", "pass", "pass", "pass",
         "Reply-To: reglement.express@autre-courrier.example\n")
courriel(4, "Service informatique <informatique@clinique-akwaba.example>", "Coupure prévue jeudi de 20 h à 21 h",
         "Bonjour à tous,\n\nLe site de rendez-vous sera coupé jeudi de 20 h à 21 h pour une mise à jour.\nVous n'avez rien à faire. En cas de question : poste 214.\n\nLe service informatique", "pass", "pass", "pass")
courriel(5, "Comptabilité Ivoire Médical <compta@ivoire-medical.example>", "Facture impayée FA-20931",
         "Bonjour,\n\nVeuillez trouver ci-joint la facture FA-20931 en retard.\n\n[pièce jointe : FA-20931.pdf.exe, 1,2 Mo]\n\nLa comptabilité", "fail", "none", "fail")
courriel(6, "Ivoire Médical <compta@ivoire-medical.example>", "Rappel : facture FA-20887 à échéance vendredi",
         "Bonjour,\n\nLa facture FA-20887 arrive à échéance vendredi. Elle est dans votre espace client,\net nos coordonnées bancaires n'ont pas changé.\n\nUne question ? Appelez votre contact habituel.", "pass", "pass", "pass")

# --- les vulnérabilités (fictives) et les demandes adressées à l'équipe
ecrire("vulnerabilites.csv", tableau([
    ["id", "machine", "probleme", "cvss", "exploitation_connue", "expose_internet"],
    ["V1", "serveur-test", "exécution de code dans un outil de développement", "9.8", "non", "non"],
    ["V2", "vpn", "contournement de l'authentification", "7.5", "oui", "oui"],
    ["V3", "imprimante-accueil", "interface d'administration sans mot de passe", "6.5", "non", "non"],
    ["V4", "site-rendezvous", "injection dans le formulaire de contact", "8.6", "oui", "oui"],
    ["V5", "serveur-fichiers", "exécution de code par le partage de fichiers", "8.8", "oui", "non"],
    ["V6", "site-rendezvous", "version du serveur affichée", "3.7", "non", "oui"],
    ["V7", "messagerie", "lecture de fichiers par un compte connecté", "7.1", "non", "oui"],
    ["V8", "poste-radiologie", "élévation de privilèges locale", "7.8", "non", "non"],
]))
ecrire("demandes.csv", tableau([
    ["id", "demande"],
    ["D1", "Une alerte signale 200 échecs de connexion cette nuit : vraie attaque ou fausse alerte ?"],
    ["D2", "Essayer d'entrer dans le site de rendez-vous, avec notre accord écrit, et dire comment"],
    ["D3", "Vérifier que nos procédures respectent ISO 27001 avant la certification"],
    ["D4", "Un rançongiciel a chiffré trois postes : contenir, collecter les preuves, remettre en marche"],
    ["D5", "Concevoir le réseau du nouveau bâtiment, avec les appareils médicaux séparés du reste"],
    ["D6", "Ajouter une analyse automatique des dépendances à chaque commit du site"],
    ["D7", "Présenter les risques et le budget sécurité de l'année au directeur"],
    ["D8", "Tenir le registre des traitements et répondre à un patient qui demande ses données"],
]))
