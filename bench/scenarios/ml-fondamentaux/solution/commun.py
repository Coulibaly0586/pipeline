"""Ce que partagent les scripts du cours : les données, les variables, le modèle."""
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUMERIQUES = ["age", "revenu_mensuel_fcfa", "montant_pret_fcfa", "duree_mois", "prets_anterieurs"]
CATEGORIELLES = ["ville", "secteur_activite", "groupe_solidaire"]
VARIABLES = NUMERIQUES + CATEGORIELLES      # ni sexe (sensible), ni relance_envoyee (fuite)
CIBLE = "defaut"


def charger():
    """Les prêts propres, coupés en entraînement (75 %) et test (25 %), toujours de la même façon."""
    d = pd.read_csv("donnees/prets_propres.csv")
    return train_test_split(d, test_size=0.25, stratify=d[CIBLE], random_state=42)


def construire(modele):
    """Le pipeline complet : préparation des données, puis le modèle."""
    preparation = ColumnTransformer([
        ("nombres", make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), NUMERIQUES),
        ("categories", OneHotEncoder(handle_unknown="ignore"), CATEGORIELLES),
    ])
    return Pipeline([("preparation", preparation), ("modele", modele)])
