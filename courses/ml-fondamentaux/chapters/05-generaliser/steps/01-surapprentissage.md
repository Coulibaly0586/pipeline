---
title: Le surapprentissage, de tes yeux
points: 40
checks:
  - name: "L'arbre sans limite connaît l'entraînement par cœur (1,000) et généralise mal (0,631)"
    run: |-
      ./py surapprentissage.py | grep 'illimitée'
    expect:
      matches: '1\.000\s+0\.631'
  - name: "La colonne « écart » montre l'écart entre entraînement et test : 0,369 pour l'arbre sans limite, 0,011 à la profondeur 4"
    run: |-
      ./py surapprentissage.py | grep -E '^ +(4|illimitée) ' | tr -s ' ' | cut -d' ' -f5 | tr '\n' ' '
    expect:
      equals: "0.011 0.369"
hints:
  - "La colonne écart, à la fin de chaque ligne : f\"  {auc_entrainement - auc_test:6.3f}\""
  - "Une ligne affiche 5 champs une fois les espaces regroupés : profondeur, AUC entraînement, AUC test, écart."
---

`surapprentissage.py` entraîne un arbre de décision de plus en plus profond, et mesure son AUC sur l'entraînement et sur le test.

```python
"""Un arbre de décision, de plus en plus profond."""
from sklearn.metrics import roc_auc_score
from sklearn.tree import DecisionTreeClassifier

from commun import CIBLE, VARIABLES, charger, construire

entrainement, test = charger()
print("profondeur  AUC entraînement  AUC test")   # à toi : ajouter une colonne « écart »
for profondeur in [1, 2, 3, 4, 6, 8, 12, None]:
    arbre = construire(DecisionTreeClassifier(max_depth=profondeur, random_state=42))
    arbre.fit(entrainement[VARIABLES], entrainement[CIBLE])
    auc_entrainement = roc_auc_score(entrainement[CIBLE], arbre.predict_proba(entrainement[VARIABLES])[:, 1])
    auc_test = roc_auc_score(test[CIBLE], arbre.predict_proba(test[VARIABLES])[:, 1])
    print(f"{str(profondeur or 'illimitée'):>10}  {auc_entrainement:16.3f}  {auc_test:8.3f}")
```

```bash
cd ~/ml-bases
./py surapprentissage.py
```

**À toi.** Ajoute une quatrième colonne, **écart** : l'AUC d'entraînement moins l'AUC de test, avec trois décimales. Puis lis le tableau :

- à faible profondeur, les deux scores sont proches, mais bas : l'arbre est trop simple (sous-apprentissage) ;
- vers 4, le test est au plus haut ;
- au-delà, l'entraînement monte jusqu'à 1,0 pendant que le test redescend : l'arbre apprend le bruit. Un écart qui se creuse est **le** signe du surapprentissage.
