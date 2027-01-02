---
title: Noter un lot, la nuit
points: 30
checks:
  - name: "noter_lot.py note les 400 demandes du lot avec le champion, et écrit predictions/lot_normal.csv"
    run: |-
      docker compose run --rm -T entrainement python entrainement/noter_lot.py donnees/lot_normal.csv > /dev/null 2>&1; champion=$(curl -s 'http://127.0.0.1:5010/api/2.0/mlflow/registered-models/alias?name=risque-credit&alias=champion' | python3 -c "import json, sys; print(json.load(sys.stdin)['model_version']['version'])"); python3 -c "
      import csv, sys
      lignes = list(csv.DictReader(open('predictions/lot_normal.csv', encoding='utf-8')))
      versions = {l['version'] for l in lignes}
      print(len(lignes), 'conforme' if versions == {sys.argv[1]} else f'versions {versions}, champion v{sys.argv[1]}')" "$champion"
    expect:
      equals: "400 conforme"
  - name: "En ligne ou par lots, la même demande reçoit la même probabilité"
    run: |-
      python3 -c "
      import csv, json, urllib.request
      ligne = next(csv.DictReader(open('donnees/lot_normal.csv', encoding='utf-8')))
      entiers = ['age', 'revenu_mensuel_fcfa', 'montant_pret_fcfa', 'duree_mois', 'prets_anterieurs']
      demande = {k: int(v) if k in entiers else v for k, v in ligne.items()}
      requete = urllib.request.Request('http://127.0.0.1:8010/predire', json.dumps(demande).encode(), {'Content-Type': 'application/json'})
      en_ligne = json.load(urllib.request.urlopen(requete))['probabilite_defaut']
      par_lot = next(l for l in csv.DictReader(open('predictions/lot_normal.csv', encoding='utf-8')) if l['id_pret'] == ligne['id_pret'])
      print('identiques' if abs(en_ligne - float(par_lot['probabilite_defaut'])) < 1e-4 else f'API {en_ligne}, lot {par_lot[\"probabilite_defaut\"]}')"
    expect:
      equals: "identiques"
  - name: "L'option --seuil change la décision, pas le modèle : à 0,5, moins de refus qu'à 0,35"
    run: |-
      t() { docker compose run --rm -T entrainement python entrainement/noter_lot.py donnees/lot_normal.csv "$@" 2> /dev/null | sed -n 's/.*taux de refus \([0-9.]*\) %.*/\1/p'; }; a=$(t); b=$(t --seuil 0.5); t > /dev/null; python3 -c "import sys; a, b = float(sys.argv[1]), float(sys.argv[2]); print('moins de refus' if b < a else f'{a} % à 0,35, {b} % à 0,5')" "$a" "$b"
    expect:
      equals: "moins de refus"
hints:
  - "« unrecognized arguments: --seuil 0.5 » : l'option n'est pas déclarée avec parser.add_argument."
  - "Des probabilités différentes en ligne et par lots : les deux doivent charger la version que pointe l'alias champion, et passer les mêmes colonnes (sans id_pret)."
---

Chaque nuit, Kori note **tous** les prêts en cours pour repérer ceux qui deviennent risqués. Une API n'est pas faite pour ça : 10 000 requêtes HTTP une par une, c'est lent et inutile. On note le lot d'un coup, avec **le même champion**.

`entrainement/noter_lot.py`, qui tourne dans l'image d'entraînement (elle a déjà MLflow, scikit-learn et pandas) :

```python
"""Note un lot de demandes avec le champion du registre : le mode par lots (batch).

    python entrainement/noter_lot.py donnees/lot_normal.csv
    python entrainement/noter_lot.py donnees/lot_normal.csv --seuil 0.5
"""

import argparse
from pathlib import Path

import mlflow
import mlflow.sklearn
import numpy as np
import pandas as pd

NOM_MODELE = "risque-credit"

parser = argparse.ArgumentParser()
parser.add_argument("lot")
# à toi : une option --seuil (un nombre décimal, 0.35 par défaut), utilisée plus bas à la place de 0.35
args = parser.parse_args()

# Le même champion que l'API, par le même alias : en ligne ou par lots, une seule source de vérité
version = mlflow.MlflowClient().get_model_version_by_alias(NOM_MODELE, "champion").version
modele = mlflow.sklearn.load_model(f"models:/{NOM_MODELE}/{version}")

demandes = pd.read_csv(args.lot)
probabilites = modele.predict_proba(demandes.drop(columns=["id_pret"]))[:, 1]
resultat = pd.DataFrame({
    "id_pret": demandes["id_pret"],
    "probabilite_defaut": probabilites.round(4),
    "decision": np.where(probabilites >= 0.35, "refus", "accord"),     # à toi : args.seuil à la place de 0.35
    "version": int(version),
})

sortie = Path("predictions") / f"{Path(args.lot).stem}.csv"
sortie.parent.mkdir(exist_ok=True)
resultat.to_csv(sortie, index=False)
taux = 100 * (resultat["decision"] == "refus").mean()
print(f"{len(resultat)} demandes notées par v{version}, taux de refus {taux:.1f} % -> {sortie}")
```

```bash
cd ~/kori
docker compose run --rm -T entrainement python entrainement/noter_lot.py donnees/lot_normal.csv
head -n 3 predictions/lot_normal.csv
```

Deux règles, qui valent pour tout modèle servi de deux façons :

- **un seul modèle** : le lot et l'API lisent le même alias `champion`. Si la nuit notait avec un autre modèle que la journée, une agence verrait deux risques différents pour le même client ;
- **la même préparation** : le `Pipeline` contient l'encodage et la mise à l'échelle, le lot n'a qu'à retirer `id_pret`. Un écart entre les données préparées à l'entraînement et en production (*training-serving skew*) est une des pannes les plus sournoises du ML : rien ne plante, les probabilités sont juste fausses.

**À toi.** Le seuil de refus est une décision de la direction des risques, pas du modèle. Ajoute une option `--seuil` (0.35 par défaut), et compare les taux de refus à 0,35 et à 0,5 sans rien réentraîner.

Dans une vraie équipe, ce script tournerait chaque nuit, lancé par un planificateur (cron, ou un orchestrateur comme Prefect ou Airflow), et écrirait dans une base plutôt qu'un CSV.
