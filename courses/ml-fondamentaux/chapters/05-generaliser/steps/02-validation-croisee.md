---
title: Régler sans tricher, par validation croisée
points: 40
checks:
  - name: "La validation croisée choisit une profondeur de 5 pour l'arbre"
    run: |-
      ./py validation.py | grep '^meilleure profondeur'
    expect:
      equals: "meilleure profondeur : 5"
  - name: "Le modèle retenu est la logistique, mesurée une seule fois sur le test : AUC 0,808"
    run: |-
      ./py validation.py | grep -c 'AUC test'; ./py validation.py | grep 'AUC test'
    expect:
      equals: "1\nmodèle retenu : logistique, AUC test 0.808"
hints:
  - "La logistique fait 0,774 en validation croisée, le meilleur arbre 0,686 : c'est elle qu'on retient."
  - "Entraîne le modèle retenu sur X et y (tout l'entraînement), puis predict_proba sur test[VARIABLES]."
---

`validation.py` cherche la meilleure profondeur d'arbre par validation croisée, **sur l'entraînement seul**, puis mesure la régression logistique de la même façon.

```python
"""Choisir la profondeur de l'arbre par validation croisée, sans toucher au test."""
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GridSearchCV, cross_val_score
from sklearn.tree import DecisionTreeClassifier

from commun import CIBLE, VARIABLES, charger, construire

entrainement, test = charger()
X, y = entrainement[VARIABLES], entrainement[CIBLE]

recherche = GridSearchCV(
    construire(DecisionTreeClassifier(random_state=42)),
    {"modele__max_depth": [2, 3, 4, 5, 6, 8, 12]},
    cv=5, scoring="roc_auc",
)
recherche.fit(X, y)
for profondeur, score in zip(recherche.cv_results_["param_modele__max_depth"], recherche.cv_results_["mean_test_score"]):
    print(f"arbre de profondeur {profondeur:2} : AUC en validation croisée {score:.3f}")
meilleure = recherche.best_params_["modele__max_depth"]
print(f"meilleure profondeur : {meilleure}")

logistique = cross_val_score(construire(LogisticRegression(max_iter=1000)), X, y, cv=5, scoring="roc_auc")
print(f"logistique : AUC en validation croisée {logistique.mean():.3f} (± {logistique.std():.3f})")

# à toi : le modèle retenu est le meilleur des deux en validation croisée.
#         Entraîne-le sur tout l'entraînement, puis affiche, une seule fois, son AUC sur le test :
#         print(f"modèle retenu : ... , AUC test {auc:.3f}")
```

```bash
cd ~/ml-bases
./py validation.py
```

Le meilleur arbre (profondeur 5) atteint 0,686 en validation croisée ; la logistique, 0,774. L'écart (± 0,037) dit que l'estimation bouge d'une part à l'autre : une différence de 0,09 est nette, une différence de 0,005 ne le serait pas.

**À toi.** Termine le script : entraîne le modèle retenu sur tout l'entraînement, et affiche son AUC sur le test, **une seule fois**, au format `modèle retenu : logistique, AUC test 0.808`. C'est le chiffre qu'on annoncera à la direction.
