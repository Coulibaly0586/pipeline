#!/usr/bin/env python3
"""Génère les transactions (synthétiques) de Sika, un service de mobile money.

    python3 generer_donnees.py

Sans dépendance, graines fixes : les fichiers sont identiques à chaque exécution.
"""

from __future__ import annotations

import csv
import math
import random
from pathlib import Path

DOSSIER = Path(__file__).parent / "donnees"
TYPES = {"transfert": 0.45, "paiement": 0.25, "retrait": 0.20, "depot": 0.10}
CANAUX = {"ussd": 0.6, "application": 0.4}
CANAUX_CAMPAGNE = {"ussd": 0.45, "application": 0.55}     # la campagne pousse à « confirmer son compte » dans l'application
VILLES = {"Abidjan": 0.45, "Bouaké": 0.12, "Yamoussoukro": 0.08, "San-Pédro": 0.08,
          "Korhogo": 0.09, "Daloa": 0.10, "Man": 0.08}
COLONNES = ["id_transaction", "heure", "type_transaction", "canal", "ville", "montant_fcfa",
            "anciennete_compte_jours", "transactions_24h", "nouveau_beneficiaire", "ratio_montant_habituel"]


def tirer(r: random.Random, poids: dict[str, float]) -> str:
    return r.choices(list(poids), weights=list(poids.values()))[0]


def transaction(r: random.Random, numero: int, prefixe: str, campagne: bool) -> dict:
    type_ = tirer(r, TYPES)
    montant = max(200, int(r.lognormvariate(9.6 if type_ != "depot" else 10.2, 0.9) / 100) * 100)
    habituel = max(0.1, r.lognormvariate(0, 0.5))
    t = {
        "id_transaction": f"{prefixe}{numero:06d}",
        "heure": int(r.triangular(0, 23.99, 17 if campagne else 13)),
        "type_transaction": type_,
        "canal": tirer(r, CANAUX_CAMPAGNE if campagne else CANAUX),
        "ville": tirer(r, VILLES),
        "montant_fcfa": min(montant, 2_000_000),
        "anciennete_compte_jours": int(r.expovariate(1 / 500)) + 1,
        "transactions_24h": min(40, int(r.expovariate(1 / 2.5))),
        "nouveau_beneficiaire": "Oui" if type_ == "transfert" and r.random() < 0.25 else "Non",
        "ratio_montant_habituel": round(habituel, 2),
    }
    t["fraude"] = fraude(r, t, campagne)
    # Un fraudeur ordinaire vide le compte : montant inhabituel, transactions en rafale. Ceux de la
    # campagne se font passer pour le client, dans l'application, le soir : des montants habituels.
    hameconnage = campagne and t["canal"] == "application" and 18 <= t["heure"] <= 23
    if t["fraude"] and r.random() < (0.15 if hameconnage else 0.7):
        t["ratio_montant_habituel"] = round(t["ratio_montant_habituel"] * r.uniform(3, 8), 2)
        t["transactions_24h"] = min(40, t["transactions_24h"] + r.randint(3, 12))
    return t


def fraude(r: random.Random, t: dict, campagne: bool) -> int:
    logit = (-5.1
             + 1.6 * (t["nouveau_beneficiaire"] == "Oui")
             + 1.1 * (t["heure"] < 5)
             + 0.9 * (t["anciennete_compte_jours"] < 30)
             + 0.6 * (t["type_transaction"] == "retrait")
             + 0.5 * math.log10(t["montant_fcfa"] / 10_000 + 1))
    if campagne and t["canal"] == "application" and 18 <= t["heure"] <= 23:
        logit += 3.4     # une campagne d'hameçonnage : des comptes anciens vidés par l'application, le soir
    return int(r.random() < 1 / (1 + math.exp(-logit)))


def lot(graine: int, n: int, prefixe: str, campagne: bool = False) -> list[dict]:
    r = random.Random(graine)
    return [transaction(r, i, prefixe, campagne) for i in range(1, n + 1)]


def ecrire(nom: str, lignes: list[dict], colonnes: list[str]) -> None:
    with open(DOSSIER / nom, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=colonnes, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(lignes)


def main() -> None:
    DOSSIER.mkdir(exist_ok=True)
    ecrire("transactions.csv", lot(7001, 30000, "TX"), COLONNES + ["fraude"])       # l'historique étiqueté
    ecrire("evaluation.csv", lot(7002, 8000, "EV"), COLONNES + ["fraude"])          # pour comparer les modèles
    jour = lot(7003, 3000, "JR")
    ecrire("lot_jour.csv", jour, COLONNES)                                           # une journée ordinaire
    ecrire("issues_lot_jour.csv", jour, ["id_transaction", "fraude"])
    campagne = lot(7004, 3000, "CP", campagne=True)
    ecrire("lot_campagne.csv", campagne, COLONNES)                                   # pendant la campagne d'hameçonnage
    ecrire("issues_lot_campagne.csv", campagne, ["id_transaction", "fraude"])
    ecrire("campagne_etiquetee.csv", lot(7005, 6000, "CE", campagne=True), COLONNES + ["fraude"])
    ecrire("evaluation_recente.csv", lot(7006, 8000, "ER", campagne=True), COLONNES + ["fraude"])


if __name__ == "__main__":
    main()
