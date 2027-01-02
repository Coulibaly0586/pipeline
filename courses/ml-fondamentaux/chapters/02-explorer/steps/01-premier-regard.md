---
title: Un premier regard
points: 40
checks:
  - name: "explorer.py donne la taille, les doublons, les revenus manquants et le taux de défaut"
    run: |-
      ./py explorer.py | head -n 4
    expect:
      equals: "4025 lignes, 13 colonnes\n25 doublons\n121 revenus manquants\ntaux de défaut : 17.2 %"
  - name: "explorer.py trouve le revenu impossible : 11 800 000 F CFA"
    run: |-
      ./py explorer.py | grep -c '11800000'
    expect:
      gt: 0
hints:
  - "d.duplicated() renvoie True pour chaque ligne identique à une ligne déjà vue : .sum() compte les True."
  - "Le taux de défaut se calcule sur les prêts uniques (d.drop_duplicates()), sinon les doublons comptent deux fois."
  - "17.2 avec un point : le format {:.1f} de Python n'utilise pas la virgule."
---

Écris `explorer.py`. Le début est donné, **les lignes marquées « à toi » sont à écrire** :

```python
"""Premier regard sur l'export des prêts de Kori."""
import pandas as pd

d = pd.read_csv("donnees/prets_bruts.csv")

print(f"{d.shape[0]} lignes, {d.shape[1]} colonnes")
# à toi : le nombre de lignes en double exact, au format « 25 doublons »
# à toi : le nombre de revenus manquants, au format « 121 revenus manquants »

uniques = d.drop_duplicates()
print(f"taux de défaut : {100 * uniques['defaut'].mean():.1f} %")

print()
print(d.dtypes)
print()
print(uniques[["age", "revenu_mensuel_fcfa", "montant_pret_fcfa", "duree_mois"]].describe().round(0))
```

```bash
cd ~/ml-bases
./py explorer.py
```

Lis la sortie comme une enquêtrice :

- **les types** : pourquoi `revenu_mensuel_fcfa` est-il un `float64`, alors que tous les revenus sont des nombres entiers ?
- **les revenus** : compare la moyenne et la médiane (`50%`). Puis regarde le maximum : un revenu mensuel de 11 800 000 F CFA chez un client de microfinance, est-ce plausible ? Ou bien deux zéros de trop à la saisie ?
- **le taux de défaut** : environ un prêt sur six. Retiens-le.
