#!/usr/bin/env python3
"""Génère les données (synthétiques) de Kori Microfinance.

Aucune dépendance, et le même résultat à chaque exécution (graine fixe) :
les CSV de donnees/ sont versionnés, ce script dit seulement d'où ils viennent.

    python3 generer_donnees.py          # réécrit donnees/*.csv

Le risque de défaut dépend surtout du poids de la mensualité dans le revenu,
de l'historique du client et du groupe solidaire. En saison sèche, les revenus
des secteurs agricoles baissent et leurs défauts augmentent : c'est la dérive
que le cours apprend à détecter, puis à corriger par un réentraînement.
"""

from __future__ import annotations

import csv
import math
import random
from pathlib import Path

DOSSIER = Path(__file__).resolve().parent / "donnees"

VILLES = ["Abidjan", "Bouaké", "Daloa", "Korhogo", "San-Pédro", "Yamoussoukro", "Man", "Gagnoa"]
POIDS_VILLES = [40, 14, 10, 8, 9, 7, 6, 6]
SECTEURS = ["Commerce", "Agriculture", "Artisanat", "Transport", "Restauration", "Élevage"]
POIDS_SECTEURS = [35, 22, 14, 12, 10, 7]
AGRICOLES = {"Agriculture", "Élevage"}
# Risque propre à chaque secteur (en logit)
RISQUE_SECTEUR = {"Commerce": 0.0, "Agriculture": 0.25, "Artisanat": 0.1, "Transport": -0.1,
                  "Restauration": 0.2, "Élevage": 0.3}
COLONNES = ["id_pret", "age", "ville", "secteur_activite", "revenu_mensuel_fcfa", "montant_pret_fcfa",
            "duree_mois", "prets_anterieurs", "groupe_solidaire"]


def arrondi(x: float, pas: int) -> int:
    return int(round(x / pas) * pas)


def client(r: random.Random, numero: int, prefixe: str, saison_seche: bool) -> dict:
    secteurs = SECTEURS
    poids = POIDS_SECTEURS
    if saison_seche:
        # Les agriculteurs empruntent davantage pour tenir jusqu'à la récolte
        poids = [24, 40, 10, 10, 6, 10]
    secteur = r.choices(secteurs, poids)[0]
    age = min(65, max(19, int(r.gauss(37, 9))))
    revenu = max(35_000, r.lognormvariate(math.log(140_000), 0.45))
    if saison_seche and secteur in AGRICOLES:
        revenu *= 0.5
    duree = r.choice([6, 9, 12, 12, 18, 24])
    montant = max(50_000, revenu * r.uniform(0.8, 3.2) * (1.5 if saison_seche else 1.0))
    return {
        "id_pret": f"{prefixe}{numero:05d}",
        "age": age,
        "ville": r.choices(VILLES, POIDS_VILLES)[0],
        "secteur_activite": secteur,
        "revenu_mensuel_fcfa": arrondi(revenu, 1000),
        "montant_pret_fcfa": arrondi(montant, 5000),
        "duree_mois": duree,
        "prets_anterieurs": min(8, int(r.expovariate(0.55))),
        "groupe_solidaire": "Oui" if r.random() < 0.45 else "Non",
    }


def defaut(r: random.Random, c: dict, saison_seche: bool) -> int:
    mensualite = c["montant_pret_fcfa"] / c["duree_mois"]
    poids = mensualite / c["revenu_mensuel_fcfa"]
    logit = (-3.0 + 10.0 * poids - 0.45 * c["prets_anterieurs"]
             - 0.90 * (c["groupe_solidaire"] == "Oui") + 0.03 * max(0, 30 - c["age"])
             + RISQUE_SECTEUR[c["secteur_activite"]])
    if saison_seche and c["secteur_activite"] in AGRICOLES:
        logit += 0.9            # la récolte n'est pas encore vendue : ce que l'ancien modèle ignore
    return int(r.random() < 1 / (1 + math.exp(-logit)))


def ecrire(nom: str, lignes: list[dict], avec_cible: bool) -> None:
    colonnes = COLONNES + (["defaut"] if avec_cible else [])
    with open(DOSSIER / nom, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=colonnes, lineterminator="\n")
        w.writeheader()
        for ligne in lignes:
            w.writerow({k: ligne[k] for k in colonnes})


def ecrire_issues(nom: str, lignes: list[dict]) -> None:
    """L'issue des prêts d'un lot, connue des mois après la demande : id_pret et defaut."""
    with open(DOSSIER / nom, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id_pret", "defaut"])
        w.writerows([ligne["id_pret"], ligne["defaut"]] for ligne in lignes)


def lot(graine: int, n: int, prefixe: str, saison_seche: bool) -> list[dict]:
    r = random.Random(graine)
    lignes = []
    for i in range(1, n + 1):
        c = client(r, i, prefixe, saison_seche)
        c["defaut"] = defaut(r, c, saison_seche)
        lignes.append(c)
    return lignes


def main() -> None:
    DOSSIER.mkdir(exist_ok=True)
    ecrire("prets.csv", lot(2025, 4000, "PR", False), True)              # l'historique d'entraînement
    ecrire("evaluation.csv", lot(2026, 600, "EV", False), True)          # le jeu d'évaluation commun
    normal, seche = lot(3001, 400, "LN", False), lot(3002, 400, "LS", True)
    ecrire("lot_normal.csv", normal, False)                              # des demandes d'un mois ordinaire
    ecrire("lot_saison_seche.csv", seche, False)                         # des demandes de saison sèche
    ecrire_issues("issues_lot_normal.csv", normal)                       # leur issue, connue à l'échéance
    ecrire_issues("issues_lot_saison_seche.csv", seche)
    ecrire("saison_seche_etiquetee.csv", lot(3003, 1500, "SS", True), True)  # leurs issues, trois mois plus tard
    ecrire("evaluation_recente.csv", lot(3004, 600, "ER", True), True)   # l'évaluation d'après la saison sèche


if __name__ == "__main__":
    main()
