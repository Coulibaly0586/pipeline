"""Nettoie l'export brut des prêts de Kori."""
import numpy as np
import pandas as pd

REVENU_MAX = 5_000_000      # au-delà, pour une microfinance : une erreur de saisie

d = pd.read_csv("donnees/prets_bruts.csv")
print(f"lu : {len(d)} lignes")

d = d.drop_duplicates()
print(f"sans doublons : {len(d)} lignes")

d.loc[d["revenu_mensuel_fcfa"] > REVENU_MAX, "revenu_mensuel_fcfa"] = np.nan
print(f"revenus manquants : {d['revenu_mensuel_fcfa'].isna().sum()}")
d = d.drop(columns=["relance_envoyee"])      # une fuite : la relance suit le retard de paiement

d.to_csv("donnees/prets_propres.csv", index=False)
print("écrit : donnees/prets_propres.csv")
