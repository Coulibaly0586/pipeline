#!/usr/bin/env python3
"""Choisit le seuil de blocage du champion sur le coût des erreurs, et l'écrit dans decision.yaml.

    python entrainement/choisir_seuil.py --evaluation donnees/evaluation.csv

Une fraude laissée passer coûte son montant ; une transaction honnête bloquée coûte
--cout-blocage (l'appel au service client, le client qui risque de partir). Le seuil
retenu minimise le coût total sur les données d'évaluation, parmi ceux qui ne bloquent
pas plus de --blocage-max des transactions : ce que le service client peut absorber.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
import yaml

from commun import CIBLE, charger, scores, version_alias


def cout(donnees: pd.DataFrame, s: pd.Series, seuil: float, cout_blocage: int) -> int:
    bloquees = s >= seuil
    fraudes = donnees[CIBLE] == 1
    return int(donnees.loc[fraudes & ~bloquees, "montant_fcfa"].sum() + cout_blocage * (~fraudes & bloquees).sum())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--evaluation", default="donnees/evaluation.csv")
    parser.add_argument("--cout-blocage", type=int, default=5000)
    parser.add_argument("--blocage-max", type=float, default=0.05)
    parser.add_argument("--sortie", type=Path, default=Path("decision.yaml"))
    args = parser.parse_args()

    version = version_alias("champion")
    donnees = pd.read_csv(args.evaluation)
    s = scores(charger(version), donnees)
    couts = {round(x / 100, 2): cout(donnees, s, x / 100, args.cout_blocage) for x in range(1, 100)
             if (s >= x / 100).mean() <= args.blocage_max}
    seuil = min(couts, key=couts.get)
    cout_0_5 = cout(donnees, s, 0.5, args.cout_blocage)      # le seuil qu'on garde sans réfléchir
    fraudes = donnees[CIBLE] == 1
    rappel = float((s[fraudes] >= seuil).mean())
    taux_blocage = float((s >= seuil).mean())

    args.sortie.write_text(
        "# Le seuil de blocage, choisi sur le coût des erreurs par entrainement/choisir_seuil.py\n"
        + yaml.safe_dump({"modele_version": int(version), "evaluation": args.evaluation, "seuil": seuil, "cout_blocage_fcfa": args.cout_blocage,
                          "blocage_max": args.blocage_max,
                          "cout_fcfa": couts[seuil], "cout_seuil_0_5_fcfa": cout_0_5,
                          "rappel": round(rappel, 3), "taux_blocage": round(taux_blocage, 4)},
                         sort_keys=False, allow_unicode=True), encoding="utf-8")
    print(f"seuil {seuil} : coût {couts[seuil]} FCFA (au seuil 0.5 : {cout_0_5} FCFA) | "
          f"rappel {rappel:.2f} | blocages {100 * taux_blocage:.1f} %")


if __name__ == "__main__":
    main()
