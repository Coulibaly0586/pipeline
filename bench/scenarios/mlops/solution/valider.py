"""Valide un fichier de prêts avant l'entraînement : un schéma, et toutes les erreurs d'un coup.

    python entrainement/valider.py donnees/prets.csv
"""

import sys

import pandas as pd
import pandera.pandas as pa
from pandera.errors import SchemaErrors

SECTEURS = ["Commerce", "Agriculture", "Artisanat", "Transport", "Restauration", "Élevage"]

SCHEMA = pa.DataFrameSchema(
    {
        "id_pret": pa.Column(str, unique=True),
        "age": pa.Column(int, pa.Check.in_range(18, 75)),
        "ville": pa.Column(str, pa.Check.str_length(1, 40)),
        "secteur_activite": pa.Column(str, pa.Check.isin(SECTEURS)),
        "revenu_mensuel_fcfa": pa.Column(int, pa.Check.in_range(1, 5_000_000)),
        "montant_pret_fcfa": pa.Column(int, pa.Check.in_range(1, 5_000_000)),
        "duree_mois": pa.Column(int, pa.Check.in_range(1, 60)),
        "prets_anterieurs": pa.Column(int, pa.Check.ge(0)),
        "groupe_solidaire": pa.Column(str, pa.Check.isin(["Oui", "Non"])),
        "defaut": pa.Column(int, pa.Check.isin([0, 1])),
    },
    # Une règle sur tout le fichier : un taux de défaut hors de 5-40 % trahit un export raté
    checks=pa.Check(lambda d: 0.05 <= d["defaut"].mean() <= 0.40, error="taux de défaut hors de 5 % à 40 %"),
    strict=True,        # aucune colonne en trop, aucune en moins
)

fichier = sys.argv[1]
try:
    SCHEMA.validate(pd.read_csv(fichier), lazy=True)   # lazy : toutes les erreurs, pas seulement la première
except SchemaErrors as erreurs:
    print(f"{fichier} : refusé")
    print(erreurs.failure_cases[["column", "check", "failure_case"]].head(10).to_string(index=False))
    sys.exit(1)
print(f"{fichier} : conforme")
