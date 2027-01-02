## Regarder avant de modéliser

La tentation est grande d'entraîner un modèle dès qu'on a les données. C'est l'erreur la plus courante. Un modèle apprend **tout** ce qu'il y a dans les données, y compris les erreurs de saisie, les doublons et les trous. On commence donc toujours par les regarder.

## pandas en cinq gestes

Une table pandas s'appelle un **DataFrame** : des lignes (les prêts) et des colonnes (les variables), chacune avec un type.

```python
import pandas as pd

d = pd.read_csv("donnees/prets_bruts.csv")
d.shape                      # (lignes, colonnes)
d.dtypes                     # le type de chaque colonne : int64, float64, str
d.head()                     # les 5 premières lignes
d["revenu_mensuel_fcfa"].isna().sum()    # combien de valeurs manquantes
d.duplicated().sum()         # combien de lignes en double exact
```

Une colonne de nombres qui contient un trou devient `float64` : pandas représente une valeur manquante par `NaN` (*not a number*), qui n'existe pas pour les entiers.

## Les statistiques descriptives

```python
d["revenu_mensuel_fcfa"].describe()
```

| Statistique | Ce qu'elle dit |
|---|---|
| `mean` (moyenne) | la somme divisée par le nombre ; **sensible** aux valeurs extrêmes |
| `50%` (médiane) | la moitié est en dessous, la moitié au-dessus ; **robuste** aux extrêmes |
| `25%` et `75%` (quartiles) | la moitié centrale des valeurs est entre les deux |
| `min`, `max` | les extrêmes : le premier endroit où chercher les erreurs |
| `std` (écart-type) | à quel point les valeurs s'éloignent de la moyenne |

Quand la moyenne est nettement au-dessus de la médiane, la distribution a une **longue traîne** : quelques valeurs très grandes tirent la moyenne vers le haut. C'est le cas des revenus, presque partout dans le monde : beaucoup de revenus modestes, quelques-uns très élevés. La médiane décrit mieux le client « typique ».

Une valeur **aberrante** n'est pas forcément fausse (un gros commerçant existe), mais une valeur **impossible** l'est : un revenu mensuel de plusieurs millions pour une microfinance, un âge de 150 ans. Le maximum la trahit souvent.

## Regrouper

```python
d["secteur_activite"].value_counts()                       # combien de prêts par secteur
d.groupby("secteur_activite")["defaut"].mean()             # le taux de défaut par secteur
```

La moyenne d'une colonne 0/1 est une **proportion** : la moyenne de `defaut` est le taux de défaut.

Le **taux de base** est la proportion de la cible dans l'ensemble des données : ici, environ un prêt sur six n'est pas remboursé. Retiens-le : au chapitre 4, il expliquera pourquoi un modèle peut avoir l'air excellent tout en étant inutile.

## Tracer

Un graphique montre ce qu'un tableau cache : une forme de distribution, un groupe à part.

```python
import matplotlib
matplotlib.use("Agg")                   # pas d'écran dans un conteneur : on écrit un fichier
import matplotlib.pyplot as plt

fig, ax = plt.subplots()
ax.hist(d["revenu_mensuel_fcfa"].dropna(), bins=50)
ax.set_xlabel("Revenu mensuel (F CFA)")
fig.savefig("figures/revenus.png", dpi=100, bbox_inches="tight")
```

Un bon graphique a un titre, des axes nommés avec leurs unités, et ne ment pas (un axe qui ne commence pas à zéro exagère les écarts d'un diagramme en barres).
