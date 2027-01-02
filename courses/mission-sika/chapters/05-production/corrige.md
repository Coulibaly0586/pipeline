## La démarche

Mesurer d'abord (le rappel, sur chaque lot, avec le modèle qui l'a noté), réentraîner ensuite, en remettant les algorithmes en concurrence et en jugeant sur des données récentes, puis recalculer le seuil, recharger, et vérifier sur le même lot.

## La vraie performance

`entrainement/performance_reelle.py` :

```python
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
```

```bash
outil python entrainement/performance_reelle.py --issues donnees/issues_lot_jour.csv
# 3000 transactions rapprochées | rappel 0.56 (48 fraudes, 21 manquées : 654300 FCFA) | blocages à tort 22
python3 outils/envoyer_lot.py donnees/lot_campagne.csv
# 3000 transactions envoyées, 0 en erreur, taux de blocage 1.6 %
outil python entrainement/performance_reelle.py --issues donnees/issues_lot_campagne.csv
# 3000 transactions rapprochées | rappel 0.27 (110 fraudes, 80 manquées : 1906900 FCFA) | blocages à tort 19
# ALERTE : rappel 0.27 sous 0.45 : réentraîner avec les fraudes récentes
```

Le taux de blocage n'a pas bougé (1,6 %) : les fraudes de la campagne ressemblent à des transactions normales, le modèle ne les voit pas, et l'alerte Prometheus reste muette. Seul le rappel, mesuré avec les issues, révèle le problème.

## Réentraîner

```bash
D="donnees/transactions.csv donnees/campagne_etiquetee.csv"
outil python entrainement/entrainer.py --algo logistique --donnees $D     # version 5
outil python entrainement/promouvoir.py 5 --evaluation donnees/evaluation_recente.csv
# candidat v5 : PR-AUC 0.3999 | champion v1 : PR-AUC 0.3469
#   application  0.3685  (champion 0.3094)
#   ussd         0.6170  (champion 0.6724)
# refusé : canal ussd : recule de 0.055
outil python entrainement/entrainer.py --algo boosting --donnees $D       # version 6
outil python entrainement/promouvoir.py 6 --evaluation donnees/evaluation_recente.csv
# candidat v6 : PR-AUC 0.5703 | champion v1 : PR-AUC 0.3469
#   application  0.5381  (champion 0.3094)
#   ussd         0.6757  (champion 0.6724)
# promu : la version 6 est le nouveau champion (precedent : v1)
outil python entrainement/choisir_seuil.py --evaluation donnees/evaluation_recente.csv
# seuil 0.07 : coût 5186900 FCFA (au seuil 0.5 : 6473100 FCFA) | rappel 0.53 | blocages 4.9 %
curl -s -X POST http://127.0.0.1:8020/recharger
# {"statut":"ok","modele":"detection-fraude","version":6,"seuil":0.07}
python3 outils/envoyer_lot.py donnees/lot_campagne.csv
outil python entrainement/performance_reelle.py --issues donnees/issues_lot_campagne.csv --version 6
# 3000 transactions rapprochées | rappel 0.55 (110 fraudes, 50 manquées : 1134900 FCFA) | blocages à tort 96
git add -A && git commit -m "Nouveau champion v6, entraîné avec la campagne ; seuil recalculé"
```

La régression logistique réentraînée progresse dans l'application mais recule sur l'USSD : la barrière la refuse, à raison. La campagne frappe « dans l'application **et** le soir » : une interaction, que la logistique (qui additionne les effets) ne sait pas représenter sans la perdre ailleurs. Le boosting, lui, la capte : PR-AUC récente de 0,347 à 0,570, sans recul sur l'USSD.

Le seuil descend (0,13 → 0,07) et le blocage monte : 4,9 % sur les données d'évaluation, et 5,2 % sur le lot de la campagne. Le plafond de 5 % est tenu sur l'évaluation, pas garanti sur chaque lot : c'est à dire à Awa, et c'est ce que surveille l'alerte Prometheus.

## Les erreurs fréquentes

- **Juger le nouveau modèle sur `evaluation.csv`.** Les données d'avant la campagne ne ressemblent plus à la production.
- **Garder l'algorithme d'hier par habitude.** On remet les candidats en concurrence : la barrière tranche.
- **Oublier le seuil.** Le nouveau modèle, avec l'ancien seuil à 0,13, bloquerait beaucoup moins que prévu.
- **Redémarrer l'API** au lieu de `/recharger` : une coupure pour la plateforme de paiement.
- **Comparer deux modèles sur deux lots différents.** `--version` permet de juger l'ancien et le nouveau sur le **même** lot.
