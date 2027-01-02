#!/usr/bin/env python3
"""La vraie performance en production : les décisions du journal, rapprochées de l'issue des transactions.

    python entrainement/performance_reelle.py --issues donnees/issues_lot_campagne.csv
    python entrainement/performance_reelle.py --issues donnees/issues_lot_campagne.csv --version 1

--version : seulement les décisions de cette version du modèle (comparer deux modèles sur le même lot).

Code de sortie 1 (ALERTE) si le rappel (la part des fraudes bloquées) passe sous --rappel-min.
"""

from __future__ import annotations

import argparse
import json
import sys

import pandas as pd


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--journal", default="journal/decisions.jsonl")
    parser.add_argument("--issues", required=True)
    parser.add_argument("--version", type=int, help="seulement les décisions de cette version")
    parser.add_argument("--rappel-min", type=float, default=0.45)
    args = parser.parse_args()

    with open(args.journal, encoding="utf-8") as f:
        journal = pd.DataFrame([json.loads(ligne) for ligne in f if ligne.strip()])
    if args.version is not None:
        journal = journal[journal["version"] == args.version]
        if journal.empty:
            print(f"aucune décision de la version {args.version} dans le journal", file=sys.stderr)
            return 2
    journal["montant_fcfa"] = journal["entree"].map(lambda e: e["montant_fcfa"])
    # Une transaction notée deux fois (un lot renvoyé) : la dernière décision fait foi
    journal = journal.drop_duplicates("id_transaction", keep="last")
    issues = pd.read_csv(args.issues)
    rapproche = issues.merge(journal, on="id_transaction")
    if rapproche.empty:
        print("aucune transaction du journal dans ce fichier d'issues", file=sys.stderr)
        return 2
    fraudes = rapproche[rapproche["fraude"] == 1]
    manquees = fraudes[fraudes["decision"] == "laisser"]
    rappel = 1 - len(manquees) / len(fraudes) if len(fraudes) else 1.0
    a_tort = int(((rapproche["fraude"] == 0) & (rapproche["decision"] == "bloquer")).sum())
    print(f"{len(rapproche)} transactions rapprochées | rappel {rappel:.2f} ({len(fraudes)} fraudes, "
          f"{len(manquees)} manquées : {int(manquees['montant_fcfa'].sum())} FCFA) | blocages à tort {a_tort}")
    if rappel < args.rappel_min:
        print(f"ALERTE : rappel {rappel:.2f} sous {args.rappel_min} : réentraîner avec les fraudes récentes")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
