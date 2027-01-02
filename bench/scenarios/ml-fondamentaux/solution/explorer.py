"""Premier regard sur l'export des prêts de Kori."""
import pandas as pd

d = pd.read_csv("donnees/prets_bruts.csv")

print(f"{d.shape[0]} lignes, {d.shape[1]} colonnes")
print(f"{d.duplicated().sum()} doublons")
print(f"{d['revenu_mensuel_fcfa'].isna().sum()} revenus manquants")

uniques = d.drop_duplicates()
print(f"taux de défaut : {100 * uniques['defaut'].mean():.1f} %")

print()
print(d.dtypes)
print()
print(uniques[["age", "revenu_mensuel_fcfa", "montant_pret_fcfa", "duree_mois"]].describe().round(0))
