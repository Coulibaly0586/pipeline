#!/usr/bin/env python3
"""Envoie un lot de demandes de prêt à l'API de scoring, comme le feraient les agences.

    python3 envoyer_lot.py donnees/lot_normal.csv
    python3 envoyer_lot.py donnees/lot_saison_seche.csv --url http://127.0.0.1:8010

Sans dépendance. Affiche le nombre de demandes envoyées et le taux de refus.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import urllib.error
import urllib.request

ENTIERS = ["age", "revenu_mensuel_fcfa", "montant_pret_fcfa", "duree_mois", "prets_anterieurs"]
TEXTES = ["ville", "secteur_activite", "groupe_solidaire"]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("lot")
    parser.add_argument("--url", default="http://127.0.0.1:8010")
    args = parser.parse_args()

    envoyees = refus = erreurs = 0
    with open(args.lot, encoding="utf-8") as f:
        for ligne in csv.DictReader(f):
            demande = {k: int(ligne[k]) for k in ENTIERS} | {k: ligne[k] for k in TEXTES}
            if ligne.get("id_pret"):        # le numéro du prêt : pour rapprocher la décision de son issue
                demande["id_pret"] = ligne["id_pret"]
            requete = urllib.request.Request(
                f"{args.url}/predire", data=json.dumps(demande).encode(),
                headers={"Content-Type": "application/json"}, method="POST")
            try:
                with urllib.request.urlopen(requete, timeout=10) as reponse:
                    refus += json.load(reponse)["decision"] == "refus"
                    envoyees += 1
            except (urllib.error.URLError, OSError) as e:
                erreurs += 1
                if erreurs == 1:
                    print(f"erreur : {e}", file=sys.stderr)
    if not envoyees:
        print("aucune demande acceptée par l'API", file=sys.stderr)
        return 1
    print(f"{envoyees} demandes envoyées, {erreurs} en erreur, taux de refus {100 * refus / envoyees:.1f} %")
    return 1 if erreurs else 0


if __name__ == "__main__":
    sys.exit(main())
