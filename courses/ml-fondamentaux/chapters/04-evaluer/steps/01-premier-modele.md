---
title: Un premier modèle, et sa référence
points: 40
checks:
  - name: "La référence a une exactitude de 0,828 sans repérer aucun défaut"
    run: |-
      ./py premier_modele.py | grep -A 2 '^référence' | tail -n 1
    expect:
      contains: "exactitude 0.828  précision 0.000  rappel 0.000  AUC 0.500"
  - name: "La régression logistique : exactitude 0,841, mais un rappel de 0,186 au seuil de 0,5"
    run: |-
      ./py premier_modele.py | grep -A 2 '^logistique' | tail -n 1
    expect:
      contains: "exactitude 0.841  précision 0.627  rappel 0.186  AUC 0.808"
hints:
  - "« ModuleNotFoundError: No module named 'commun' » : commun.py doit être dans ~/ml-bases, à côté de premier_modele.py."
  - "« FileNotFoundError: donnees/prets_propres.csv » : lance d'abord ./py nettoyer.py (chapitre 3)."
  - "Le rappel s'affiche entre la précision et l'AUC, sur le même modèle : f\"  rappel {recall_score(test[CIBLE], prediction):.3f}\""
---

D'abord, ce que tous les scripts du cours vont partager : `commun.py`. Les variables du modèle (ni `sexe`, ni `relance_envoyee`), la coupe entraînement/test, et le pipeline.

```python
"""Ce que partagent les scripts du cours : les données, les variables, le modèle."""
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUMERIQUES = ["age", "revenu_mensuel_fcfa", "montant_pret_fcfa", "duree_mois", "prets_anterieurs"]
CATEGORIELLES = ["ville", "secteur_activite", "groupe_solidaire"]
VARIABLES = NUMERIQUES + CATEGORIELLES      # ni sexe (sensible), ni relance_envoyee (fuite)
CIBLE = "defaut"


def charger():
    """Les prêts propres, coupés en entraînement (75 %) et test (25 %), toujours de la même façon."""
    d = pd.read_csv("donnees/prets_propres.csv")
    return train_test_split(d, test_size=0.25, stratify=d[CIBLE], random_state=42)


def construire(modele):
    """Le pipeline complet : préparation des données, puis le modèle."""
    preparation = ColumnTransformer([
        ("nombres", make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), NUMERIQUES),
        ("categories", OneHotEncoder(handle_unknown="ignore"), CATEGORIELLES),
    ])
    return Pipeline([("preparation", preparation), ("modele", modele)])
```

Puis `premier_modele.py` : la référence naïve, face à une régression logistique, le modèle de classification le plus simple.

```python
"""Un premier modèle, comparé à une référence qui ne réfléchit pas."""
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, precision_score, recall_score, roc_auc_score

from commun import CIBLE, VARIABLES, charger, construire

entrainement, test = charger()
print(f"entraînement : {len(entrainement)} prêts, test : {len(test)} prêts")

for nom, modele in [("référence", DummyClassifier(strategy="most_frequent")),
                    ("logistique", LogisticRegression(max_iter=1000))]:
    pipeline = construire(modele).fit(entrainement[VARIABLES], entrainement[CIBLE])
    proba = pipeline.predict_proba(test[VARIABLES])[:, 1]      # probabilité de défaut
    prediction = (proba >= 0.5).astype(int)                     # 1 = « ce prêt finira en défaut »
    vn, fp, fn, vp = confusion_matrix(test[CIBLE], prediction).ravel()
    print(f"\n{nom}")
    print(f"  matrice de confusion : {vp} défauts repérés, {fn} manqués, {fp} fausses alertes, {vn} bons clients reconnus")
    print(f"  exactitude {accuracy_score(test[CIBLE], prediction):.3f}"
          f"  précision {precision_score(test[CIBLE], prediction, zero_division=0):.3f}"
          # à toi : afficher aussi le rappel, avec recall_score, comme la précision
          f"  AUC {roc_auc_score(test[CIBLE], proba):.3f}")
```

```bash
cd ~/ml-bases
./py premier_modele.py
```

Lis les deux lignes de près. La logistique n'a que 1,3 point d'exactitude de plus que la référence… et pourtant elle est bien meilleure : son AUC est de 0,81 contre 0,5. Mais au seuil de 0,5, elle ne repère que 32 défauts sur 172 : un rappel de 0,19. Kori accorderait encore 140 prêts qui ne seront pas remboursés. Le problème n'est pas le modèle, c'est le seuil : c'est l'étape suivante.
