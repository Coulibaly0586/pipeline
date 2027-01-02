"""Envoie des demandes de prêt à l'API, comme le feraient les agences.

    python trafic.py --par-seconde 10                 sans fin
    python trafic.py --clients 20 --duree 60          aussi vite que possible, pendant 60 s

Sans dépendance. Affiche un bilan par minute (et à la fin) : demandes, erreurs, latence, versions servies.
"""

from __future__ import annotations

import argparse
import csv
import itertools
import json
import sys
import threading
import time
import urllib.request
from collections import Counter

ENTIERS = ["age", "revenu_mensuel_fcfa", "montant_pret_fcfa", "duree_mois", "prets_anterieurs"]
TEXTES = ["ville", "secteur_activite", "groupe_solidaire"]
verrou = threading.Lock()
versions: Counter = Counter()
decisions: Counter = Counter()
latences: list[float] = []
erreurs = 0


def bilan() -> int:
    """Affiche la période écoulée, remet les compteurs à zéro, et rend le nombre d'erreurs."""
    global erreurs
    with verrou:
        ms = sorted(latences) or [0.0]
        total = sum(versions.values())
        servies = ", ".join(f"v{v} {100 * n / total:.0f} %" for v, n in sorted(versions.items()))
        print(f"{total} demandes, {erreurs} erreurs, p95 {1000 * ms[int(0.95 * (len(ms) - 1))]:.0f} ms, "
              f"refus {100 * decisions['refus'] / max(total, 1):.0f} %, servies par : {servies or 'personne'}", flush=True)
        n, erreurs = erreurs, 0
        versions.clear(), decisions.clear(), latences.clear()
        return n


def client(url: str, demandes, pause: float, fin: float) -> None:
    global erreurs
    while time.monotonic() < fin:
        debut = time.monotonic()
        with verrou:
            corps = next(demandes)
        try:
            requete = urllib.request.Request(url, data=corps, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(requete, timeout=10) as r:
                reponse = json.load(r)
            with verrou:
                versions[reponse["version"]] += 1
                decisions[reponse["decision"]] += 1
                latences.append(time.monotonic() - debut)
        except OSError as e:
            with verrou:
                erreurs += 1
            print(f"erreur : {e}", file=sys.stderr, flush=True)
        time.sleep(max(0.0, pause - (time.monotonic() - debut)))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--url", default="http://kori-api/predire")
    parser.add_argument("--lot", default="donnees/lot_normal.csv")
    parser.add_argument("--clients", type=int, default=4)
    parser.add_argument("--par-seconde", type=float, default=0, help="débit total visé (0 : au maximum)")
    parser.add_argument("--duree", type=float, default=float("inf"), help="en secondes (sans fin par défaut)")
    args = parser.parse_args()

    with open(args.lot, encoding="utf-8") as f:
        lot = [json.dumps({k: int(x[k]) for k in ENTIERS} | {k: x[k] for k in TEXTES}).encode() for x in csv.DictReader(f)]
    demandes, fin = itertools.cycle(lot), time.monotonic() + args.duree
    pause = args.clients / args.par_seconde if args.par_seconde else 0.0
    for _ in range(args.clients):
        threading.Thread(target=client, args=(args.url, demandes, pause, fin), daemon=True).start()
    total_erreurs = 0
    while (reste := fin - time.monotonic()) > 0:
        time.sleep(min(60, reste))
        if fin - time.monotonic() <= 0:
            time.sleep(1)          # les dernières réponses
        total_erreurs += bilan()
    return 1 if total_erreurs else 0


if __name__ == "__main__":
    sys.exit(main())
