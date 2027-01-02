---
title: Voir les données
points: 40
checks:
  - name: "figures/revenus.png et figures/defaut_par_secteur.png sont de vraies images PNG"
    run: |-
      for f in figures/revenus.png figures/defaut_par_secteur.png; do head -c 4 "$f" 2> /dev/null | tail -c 3; echo; done | tr -d '\n'
    expect:
      equals: "PNGPNG"
  - name: "graphiques.py nomme le secteur au plus fort taux de défaut : l'élevage, 20,6 %"
    run: |-
      ./py graphiques.py
    expect:
      contains: "secteur le plus risqué : Élevage (20.6 %)"
hints:
  - "« No such file or directory: 'figures/…' » : crée le dossier avant d'écrire les images (mkdir -p figures, ou os.makedirs dans le script)."
  - "idxmax() donne l'étiquette de la plus grande valeur d'une série, max() sa valeur."
---

Écris `graphiques.py` : la distribution des revenus, et le taux de défaut par secteur.

```python
"""Deux graphiques sur les prêts de Kori."""
import os

import matplotlib
matplotlib.use("Agg")             # pas d'écran dans le conteneur : on écrit des fichiers
import matplotlib.pyplot as plt
import pandas as pd

d = pd.read_csv("donnees/prets_bruts.csv").drop_duplicates()
os.makedirs("figures", exist_ok=True)

# 1. La distribution des revenus (sans la faute de saisie, qui écraserait tout le graphique)
revenus = d["revenu_mensuel_fcfa"].dropna()
revenus = revenus[revenus < 2_000_000]
fig, ax = plt.subplots(figsize=(8, 4))
ax.hist(revenus, bins=50, color="#3b6ea5")
ax.axvline(revenus.median(), color="black", linestyle="--", label=f"médiane : {revenus.median():,.0f} F CFA")
ax.axvline(revenus.mean(), color="#c0392b", label=f"moyenne : {revenus.mean():,.0f} F CFA")
ax.set_title("Revenu mensuel des emprunteurs")
ax.set_xlabel("Revenu mensuel (F CFA)")
ax.set_ylabel("Nombre de prêts")
ax.legend()
fig.savefig("figures/revenus.png", dpi=100, bbox_inches="tight")

# 2. Le taux de défaut par secteur
taux = d.groupby("secteur_activite")["defaut"].mean().sort_values()
fig, ax = plt.subplots(figsize=(8, 4))
ax.barh(taux.index, 100 * taux.values, color="#3b6ea5")
ax.axvline(100 * d["defaut"].mean(), color="black", linestyle="--", label="ensemble des prêts")
ax.set_title("Taux de défaut par secteur d'activité")
ax.set_xlabel("Prêts non remboursés (%)")
ax.legend()
fig.savefig("figures/defaut_par_secteur.png", dpi=100, bbox_inches="tight")

print(taux.round(3))
# à toi : afficher « secteur le plus risqué : Élevage (20.6 %) », calculé à partir de taux
```

```bash
cd ~/ml-bases
./py graphiques.py
ls -l figures/
```

Ouvre les deux images (par `scp` vers ton poste, ou dans l'explorateur de fichiers de ton éditeur) :

- **les revenus** : une bosse à gauche et une longue traîne à droite. La moyenne est tirée vers le haut par quelques gros revenus : la médiane décrit mieux le client typique.
- **les secteurs** : de 15 % à 21 % de défauts. Le secteur est une information utile au modèle, mais les écarts restent modestes : il ne suffira pas à lui seul.
