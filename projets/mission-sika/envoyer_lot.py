#!/usr/bin/env python3
"""Envoie un lot de transactions à l'API de scoring, comme le ferait la plateforme de paiement.

    python3 envoyer_lot.py donnees/lot_jour.csv
    python3 envoyer_lot.py donnees/lot_campagne.csv --url http://127.0.0.1:8020

Sans dépendance. Affiche le nombre de transactions envoyées et le taux de blocage.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import urllib.error
import urllib.request

ENTIERS = ["heure", "montant_fcfa", "anciennete_compte_jours", "transactions_24h"]
DECIMAUX = ["ratio_montant_habituel"]
TEXTES = ["id_transaction", "type_transaction", "canal", "ville", "nouveau_beneficiaire"]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("lot")
    parser.add_argument("--url", default="http://127.0.0.1:8020")
    args = parser.parse_args()

    envoyees = bloquees = erreurs = 0
    with open(args.lot, encoding="utf-8") as f:
        for ligne in csv.DictReader(f):
            transaction = ({k: int(ligne[k]) for k in ENTIERS} | {k: float(ligne[k]) for k in DECIMAUX}
                           | {k: ligne[k] for k in TEXTES})
            requete = urllib.request.Request(
                f"{args.url}/score", data=json.dumps(transaction).encode(),
                headers={"Content-Type": "application/json"}, method="POST")
            try:
                with urllib.request.urlopen(requete, timeout=10) as reponse:
                    bloquees += json.load(reponse)["decision"] == "bloquer"
                    envoyees += 1
            except (urllib.error.URLError, OSError) as e:
                erreurs += 1
                if erreurs == 1:
                    print(f"erreur : {e}", file=sys.stderr)
    if not envoyees:
        print("aucune transaction acceptée par l'API", file=sys.stderr)
        return 1
    print(f"{envoyees} transactions envoyées, {erreurs} en erreur, taux de blocage {100 * bloquees / envoyees:.1f} %")
    return 1 if erreurs else 0


if __name__ == "__main__":
    sys.exit(main())
