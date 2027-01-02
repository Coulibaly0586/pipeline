"""Compare les comptes de l'application avec le personnel, et signale ce qui n'a pas de raison d'exister."""
import csv
from datetime import date

AUJOURDHUI = date(2027, 1, 2)         # la date de la revue, fixée pour que chacun trouve le même résultat
DORMANT = 90                          # jours sans connexion
INCOMPATIBLES = {"medecin", "pharmacien"}          # celui qui prescrit ne délivre pas


def lire(fichier):
    with open(f"donnees/{fichier}.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


personnel = {p["matricule"]: p for p in lire("personnel")}
matrice = {(x["fonction"], x["role"]) for x in lire("matrice")}
anomalies = []
for c in lire("comptes"):
    if c["actif"] != "oui":
        continue
    roles = set(c["roles"].split(";"))
    personne = personnel.get(c["matricule"])
    if c["type"] == "partage":
        anomalies.append((c["compte"], "partage"))
    elif personne is None or personne["statut"] != "present":
        anomalies.append((c["compte"], "orphelin"))
    if (AUJOURDHUI - date.fromisoformat(c["derniere_connexion"])).days > DORMANT:
        anomalies.append((c["compte"], "dormant"))
    if INCOMPATIBLES <= roles:
        anomalies.append((c["compte"], "cumul"))
    if personne and any((personne["fonction"], r) not in matrice for r in roles):
        anomalies.append((c["compte"], "excessif"))

with open("revue/anomalies.csv", "w", encoding="utf-8", newline="\n") as f:
    f.write("compte,anomalie\n" + "".join(f"{c},{a}\n" for c, a in sorted(anomalies)))
print(len(anomalies), "anomalies")
