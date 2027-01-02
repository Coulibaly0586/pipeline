---
title: La fuite de données
points: 40
checks:
  - name: "fuite.py montre l'AUC trop belle avec relance_envoyee, et l'AUC honnête sans"
    run: |-
      ./py fuite.py | python3 -c "
      import re, sys
      s = sys.stdin.read()
      avec = float(re.search(r'avec relance_envoyee : AUC ([0-9.]+)', s).group(1))
      sans = float(re.search(r'sans relance_envoyee : AUC ([0-9.]+)', s).group(1))
      print(avec > 0.9, 0.7 < sans < 0.88)"
    expect:
      equals: "True True"
  - name: "prets_propres.csv n'a plus la fuite (relance_envoyee), mais garde le sexe pour l'audit"
    run: |-
      head -n 1 donnees/prets_propres.csv | tr ',' '\n' | grep -cxE 'relance_envoyee|sexe'; head -n 1 donnees/prets_propres.csv | tr ',' '\n' | grep -cx 'sexe'
    expect:
      matches: '^1\n1$'
hints:
  - "fuite.py lit l'export brut (dédoublonné) : c'est le seul fichier qui a encore relance_envoyee une fois le nettoyage corrigé."
  - "Dans nettoyer.py, d.drop(columns=['relance_envoyee']) retire la colonne, avant d'écrire le fichier propre."
  - "Le sexe reste dans le fichier : c'est la liste des variables du modèle (chapitre 4) qui l'écarte."
---

Vois la fuite de tes yeux. `fuite.py` entraîne deux fois le même modèle simple, avec et sans `relance_envoyee`, et compare leur AUC (la théorie du chapitre 4 la détaille : 0,5 est le hasard, 1 la perfection).

```python
"""Deux modèles : l'un lit relance_envoyee, l'autre non."""
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler

d = pd.read_csv("donnees/prets_bruts.csv").drop_duplicates()
d.loc[d["revenu_mensuel_fcfa"] > 5_000_000, "revenu_mensuel_fcfa"] = float("nan")
entrainement, test = train_test_split(d, test_size=0.25, stratify=d["defaut"], random_state=42)

HONNETES = ["age", "revenu_mensuel_fcfa", "montant_pret_fcfa", "duree_mois", "prets_anterieurs"]
for nom, variables in [("avec", HONNETES + ["relance_envoyee"]), ("sans", HONNETES)]:
    modele = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(max_iter=1000))
    modele.fit(entrainement[variables], entrainement["defaut"])
    auc = roc_auc_score(test["defaut"], modele.predict_proba(test[variables])[:, 1])
    print(f"{nom} relance_envoyee : AUC {auc:.3f}")
```

```bash
cd ~/ml-bases
./py fuite.py
```

Avec la relance, le modèle paraît presque parfait. Mais une relance part **après** un retard de paiement : au moment d'une demande de prêt, elle n'existe pas encore. Ce modèle-là s'effondrerait le premier jour.

**À toi.** Corrige `nettoyer.py` pour que `prets_propres.csv` n'ait plus la colonne `relance_envoyee`, puis relance-le. Garde `sexe` : le modèle ne le lira pas, mais il servira à l'audit d'équité du chapitre 6.

```bash
./py nettoyer.py
head -n 1 donnees/prets_propres.csv
```
