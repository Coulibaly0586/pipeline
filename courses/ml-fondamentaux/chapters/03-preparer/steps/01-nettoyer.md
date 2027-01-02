---
title: Nettoyer l'export
points: 40
checks:
  - name: "donnees/prets_propres.csv : 4 000 prêts, sans doublon"
    run: |-
      ./py -c "import pandas as pd; d = pd.read_csv('donnees/prets_propres.csv'); print(len(d), d['id_pret'].is_unique)"
    expect:
      equals: "4000 True"
  - name: "Plus aucun revenu impossible (au-delà de 5 000 000 F CFA) : la faute de saisie est devenue une valeur manquante"
    run: |-
      ./py -c "import pandas as pd; r = pd.read_csv('donnees/prets_propres.csv')['revenu_mensuel_fcfa']; print(int(r.max()) <= 5_000_000, int(r.isna().sum()))"
    expect:
      equals: "True 121"
  - name: "Le fichier brut n'est pas modifié : on nettoie une copie"
    run: |-
      wc -l < donnees/prets_bruts.csv | tr -d ' '
    expect:
      equals: "4026"
hints:
  - "121 valeurs manquantes : les 120 de l'export, plus la faute de saisie remplacée par NaN (pas supprimée)."
  - "d.loc[condition, 'colonne'] = valeur modifie seulement les lignes où la condition est vraie."
  - "4 000 lignes : drop_duplicates() compare toutes les colonnes ; un même prêt exporté deux fois a des lignes identiques."
---

Écris `nettoyer.py` : il lit l'export brut, et écrit une version propre dans `donnees/prets_propres.csv`. **Le fichier brut n'est jamais modifié** : si le nettoyage se trompe, on peut toujours recommencer.

```python
"""Nettoie l'export brut des prêts de Kori."""
import numpy as np
import pandas as pd

REVENU_MAX = 5_000_000      # au-delà, pour une microfinance : une erreur de saisie

d = pd.read_csv("donnees/prets_bruts.csv")
print(f"lu : {len(d)} lignes")

d = d.drop_duplicates()
print(f"sans doublons : {len(d)} lignes")

# à toi : remplacer par une valeur manquante (np.nan) les revenus au-delà de REVENU_MAX
#         puis afficher combien de revenus sont manquants

d.to_csv("donnees/prets_propres.csv", index=False)
print("écrit : donnees/prets_propres.csv")
```

```bash
cd ~/ml-bases
./py nettoyer.py
```

On ne remplit **pas** encore les revenus manquants : l'imputation se fera dans le pipeline du modèle, calculée sur les seules données d'entraînement (voir la théorie).
