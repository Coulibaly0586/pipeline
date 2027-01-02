#!/usr/bin/env python3
"""Génère l'export brut (synthétique) des prêts de Kori Microfinance.

Aucune dépendance, et le même résultat à chaque exécution (graine fixe) :
le CSV est versionné, ce script dit seulement d'où il vient.

    python3 generer_donnees.py          # réécrit donnees/prets_bruts.csv

Un export réel n'est jamais propre. Celui-ci contient, volontairement :
  - des doublons (le même prêt exporté deux fois) ;
  - des revenus manquants, et une faute de saisie (un revenu cent fois trop grand) ;
  - relance_envoyee : une relance envoyée APRÈS un retard de paiement. Elle dit
    presque la réponse, mais elle n'existe pas au moment de la demande : une fuite ;
  - sexe : le risque n'en dépend pas, mais les secteurs d'activité, si. Un modèle
    qui ne lit pas le sexe peut quand même traiter différemment hommes et femmes.
"""

from __future__ import annotations

import csv
import math
import random
from datetime import date, timedelta
from pathlib import Path

DOSSIER = Path(__file__).resolve().parent / "donnees"

VILLES = ["Abidjan", "Bouaké", "Daloa", "Korhogo", "San-Pédro", "Yamoussoukro", "Man", "Gagnoa"]
POIDS_VILLES = [40, 14, 10, 8, 9, 7, 6, 6]
# Les secteurs ne se répartissent pas de la même façon entre hommes et femmes
SECTEURS = ["Commerce", "Agriculture", "Artisanat", "Transport", "Restauration", "Élevage"]
POIDS_FEMMES = [45, 15, 12, 2, 22, 4]
POIDS_HOMMES = [25, 30, 16, 22, 2, 5]
RISQUE_SECTEUR = {"Commerce": 0.0, "Agriculture": 0.25, "Artisanat": 0.1, "Transport": 0.35,
                  "Restauration": 0.2, "Élevage": 0.3}
COLONNES = ["id_pret", "date_demande", "age", "sexe", "ville", "secteur_activite", "revenu_mensuel_fcfa",
            "montant_pret_fcfa", "duree_mois", "prets_anterieurs", "groupe_solidaire", "relance_envoyee", "defaut"]


def arrondi(x: float, pas: int) -> int:
    return int(round(x / pas) * pas)


def pret(r: random.Random, numero: int) -> dict:
    sexe = "F" if r.random() < 0.55 else "M"
    secteur = r.choices(SECTEURS, POIDS_FEMMES if sexe == "F" else POIDS_HOMMES)[0]
    age = min(65, max(19, int(r.gauss(37, 9))))
    revenu = max(35_000, r.lognormvariate(math.log(140_000), 0.45))
    duree = r.choice([6, 9, 12, 12, 18, 24])
    montant = max(50_000, revenu * r.uniform(0.8, 3.2))
    anterieurs = min(8, int(r.expovariate(0.55)))
    groupe = "Oui" if r.random() < 0.45 else "Non"
    poids = (montant / duree) / revenu
    logit = (-3.0 + 10.0 * poids - 0.45 * anterieurs - 0.90 * (groupe == "Oui")
             + 0.03 * max(0, 30 - age) + RISQUE_SECTEUR[secteur])
    defaut = int(r.random() < 1 / (1 + math.exp(-logit)))
    # La relance suit un retard de paiement : presque toujours quand le prêt finit en défaut
    relance = int(r.random() < (0.93 if defaut else 0.06))
    return {
        "id_pret": f"PR{numero:05d}",
        "date_demande": (date(2025, 1, 2) + timedelta(days=r.randrange(360))).isoformat(),
        "age": age, "sexe": sexe, "ville": r.choices(VILLES, POIDS_VILLES)[0], "secteur_activite": secteur,
        "revenu_mensuel_fcfa": arrondi(revenu, 1000), "montant_pret_fcfa": arrondi(montant, 5000),
        "duree_mois": duree, "prets_anterieurs": anterieurs, "groupe_solidaire": groupe,
        "relance_envoyee": relance, "defaut": defaut,
    }


def main() -> None:
    r = random.Random(2025)
    prets = [pret(r, i) for i in range(1, 4001)]
    for p in r.sample(prets, 120):           # revenus non renseignés
        p["revenu_mensuel_fcfa"] = ""
    faute = prets[1233]                      # deux zéros de trop à la saisie
    faute["revenu_mensuel_fcfa"] = int(faute["revenu_mensuel_fcfa"] or 150_000) * 100
    doublons = r.sample(prets, 25)           # le même prêt, exporté deux fois
    lignes = prets + doublons
    r.shuffle(lignes)
    DOSSIER.mkdir(exist_ok=True)
    with open(DOSSIER / "prets_bruts.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLONNES, lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)


if __name__ == "__main__":
    main()
