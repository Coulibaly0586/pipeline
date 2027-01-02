---
title: Ce qui compte pour le modèle
points: 40
checks:
  - name: "La durée du prêt compte le plus pour le modèle, la ville presque rien"
    run: |-
      ./py expliquer.py | sed -n '2p;9p' | tr -s ' ' | cut -d' ' -f2 | tr '\n' ' '
    expect:
      equals: "duree_mois ville"
  - name: "explication.yaml nomme les trois variables qui comptent le plus, dans l'ordre"
    run: |-
      ./py -c "import yaml; print(' '.join(yaml.safe_load(open('explication.yaml'))['variables_principales']))"
    expect:
      equals: "duree_mois montant_pret_fcfa revenu_mensuel_fcfa"
  - name: "explication.yaml dit, en une phrase, pourquoi ce classement est plausible pour le métier"
    run: |-
      ./py -c "import yaml; print(len(str(yaml.safe_load(open('explication.yaml'))['lecture'])) > 30)"
    expect:
      equals: "True"
hints:
  - "variables_principales est une liste YAML : une ligne « - duree_mois » par variable, dans l'ordre du script."
  - "La clé lecture attend une phrase d'au moins 30 caractères : pourquoi la durée, le montant et le revenu comptent-ils pour un remboursement ?"
---

`expliquer.py` mélange tour à tour chaque variable du jeu de test, et mesure la perte d'AUC.

```python
"""Quelles variables comptent pour le modèle ?"""
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression

from commun import CIBLE, VARIABLES, charger, construire

entrainement, test = charger()
modele = construire(LogisticRegression(max_iter=1000)).fit(entrainement[VARIABLES], entrainement[CIBLE])

# Mélanger une variable au hasard, et mesurer combien l'AUC baisse : plus elle baisse, plus la variable compte.
resultat = permutation_importance(modele, test[VARIABLES], test[CIBLE], scoring="roc_auc", n_repeats=10, random_state=42)
importance = pd.Series(resultat.importances_mean, index=VARIABLES).sort_values(ascending=False)
print("perte d'AUC quand on mélange la variable :")
for variable, perte in importance.items():
    print(f"  {variable:20} {perte:.3f}")
```

```bash
cd ~/ml-bases
./py expliquer.py
```

Le classement a du sens pour le métier : la durée, le montant et le revenu décident du **poids de la mensualité** dans le budget du client ; l'historique (`prets_anterieurs`) et le groupe solidaire viennent ensuite. La ville ne sert à rien au modèle : tant mieux, elle n'a pas de raison de décider d'un prêt.

**À toi.** Consigne l'explication dans `explication.yaml` :

```yaml
variables_principales:     # les trois premières, dans l'ordre
  - ...
lecture: à toi, en une phrase pour la direction
```
