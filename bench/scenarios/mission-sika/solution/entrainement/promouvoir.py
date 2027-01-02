#!/usr/bin/env python3
"""La barrière : promeut une version au rang de champion, seulement si elle fait au moins aussi bien.

    python entrainement/promouvoir.py 3 --evaluation donnees/evaluation.csv
    python entrainement/promouvoir.py 3 --evaluation donnees/evaluation.csv --essai

Le candidat et le champion sont évalués sur les MÊMES données : PR-AUC globale, et
par canal (ussd, application). Refusé (code 1) si le candidat est sous le seuil, fait
moins bien que le champion, ou laisse tomber un canal. L'ancien champion devient
« precedent » : c'est le retour arrière. --essai : juger sans rien promouvoir.
"""

from __future__ import annotations

import argparse
import sys

import mlflow
import pandas as pd
from sklearn.metrics import average_precision_score

from commun import CIBLE, NOM_MODELE, charger, scores, version_alias

SEGMENT = "canal"


def evaluer(version: str, donnees: pd.DataFrame) -> tuple[float, dict[str, float]]:
    s = scores(charger(version), donnees)
    par_canal = {c: float(average_precision_score(g[CIBLE], s[g.index])) for c, g in donnees.groupby(SEGMENT)}
    return float(average_precision_score(donnees[CIBLE], s)), par_canal


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("version", help="la version candidate")
    parser.add_argument("--evaluation", default="donnees/evaluation.csv")
    parser.add_argument("--seuil", type=float, default=0.25, help="PR-AUC minimale")
    parser.add_argument("--tolerance", type=float, default=0.005, help="recul toléré face au champion")
    parser.add_argument("--essai", action="store_true", help="juger sans rien promouvoir (une pull request)")
    args = parser.parse_args()

    donnees = pd.read_csv(args.evaluation)
    champion = version_alias("champion")
    if champion == args.version:
        print(f"la version {args.version} est déjà le champion")
        return 0
    candidat, canaux = evaluer(args.version, donnees)
    pr_champion, canaux_champion = evaluer(champion, donnees) if champion else (None, {})
    print(f"candidat v{args.version} : PR-AUC {candidat:.4f}"
          + (f" | champion v{champion} : PR-AUC {pr_champion:.4f}" if champion else " | pas encore de champion"))
    for c, v in sorted(canaux.items()):
        print(f"  {c:12} {v:.4f}" + (f"  (champion {canaux_champion[c]:.4f})" if c in canaux_champion else ""))

    motifs = []
    if candidat < args.seuil:
        motifs.append(f"PR-AUC sous le seuil de {args.seuil}")
    if pr_champion is not None and candidat < pr_champion - args.tolerance:
        motifs.append("moins bon que le champion")
    motifs += [f"canal {c} : recule de {canaux_champion[c] - v:.3f}" for c, v in canaux.items()
               if c in canaux_champion and canaux_champion[c] - v > 0.03]
    if motifs:
        print("refusé : " + " ; ".join(motifs), file=sys.stderr)
        return 1
    if args.essai:
        print(f"accepté : la version {args.version} serait promue (essai, aucun alias modifié)")
        return 0

    client = mlflow.MlflowClient()
    client.set_model_version_tag(NOM_MODELE, args.version, "pr_auc_evaluation", f"{candidat:.4f}")
    if champion:
        client.set_registered_model_alias(NOM_MODELE, "precedent", champion)
    client.set_registered_model_alias(NOM_MODELE, "champion", args.version)
    print(f"promu : la version {args.version} est le nouveau champion"
          + (f" (precedent : v{champion})" if champion else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
