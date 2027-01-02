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
print(f"secteur le plus risqué : {taux.idxmax()} ({100 * taux.max():.1f} %)")
