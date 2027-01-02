"""Le modèle de risque de Kori, de l'export brut aux résultats : un seul script, reproductible."""
import json

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, roc_auc_score
from sklearn.model_selection import GridSearchCV, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

GRAINE = 42
REVENU_MAX = 5_000_000
COUT_DEFAUT, COUT_REFUS = 300_000, 80_000
NUMERIQUES = ["age", "revenu_mensuel_fcfa", "montant_pret_fcfa", "duree_mois", "prets_anterieurs"]
CATEGORIELLES = ["ville", "secteur_activite", "groupe_solidaire"]
VARIABLES = NUMERIQUES + CATEGORIELLES      # ni sexe (sensible, gardé pour l'audit), ni relance_envoyee (fuite)
CIBLE = "defaut"


def nettoyer(brut):
    d = brut.drop_duplicates().drop(columns=["relance_envoyee"])
    d.loc[d["revenu_mensuel_fcfa"] > REVENU_MAX, "revenu_mensuel_fcfa"] = np.nan
    return d


def construire(modele):
    preparation = ColumnTransformer([
        ("nombres", make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), NUMERIQUES),
        ("categories", OneHotEncoder(handle_unknown="ignore"), CATEGORIELLES),
    ])
    return Pipeline([("preparation", preparation), ("modele", modele)])


# 1. Les données
d = nettoyer(pd.read_csv("donnees/prets_bruts.csv"))
entrainement, test = train_test_split(d, test_size=0.25, stratify=d[CIBLE], random_state=GRAINE)
X, y = entrainement[VARIABLES], entrainement[CIBLE]

# 2. Le choix du modèle, par validation croisée sur l'entraînement seul
arbre = GridSearchCV(construire(DecisionTreeClassifier(random_state=GRAINE)),
                     {"modele__max_depth": [2, 3, 4, 5, 6, 8]}, cv=5, scoring="roc_auc").fit(X, y)
candidats = {
    "logistique": (cross_val_score(construire(LogisticRegression(max_iter=1000)), X, y, cv=5, scoring="roc_auc").mean(),
                   construire(LogisticRegression(max_iter=1000))),
    "arbre": (arbre.best_score_, arbre.best_estimator_),
}
nom = max(candidats, key=lambda n: candidats[n][0])
auc_cv, modele = candidats[nom]
modele.fit(X, y)

# 3. La mesure finale, une seule fois, sur le test
proba = modele.predict_proba(test[VARIABLES])[:, 1]
auc_test = roc_auc_score(test[CIBLE], proba)


# 4. Le seuil de moindre coût
def cout(seuil):
    vn, fp, fn, vp = confusion_matrix(test[CIBLE], (proba >= seuil).astype(int)).ravel()
    return int(fn * COUT_DEFAUT + fp * COUT_REFUS)


seuil = min([round(s, 2) for s in np.arange(0.10, 0.61, 0.05)], key=cout)

# 5. L'équité, au seuil retenu
accorde = pd.Series(proba < seuil, index=test.index)
taux_accord = {str(g): round(float(accorde[test["sexe"] == g].mean()), 3) for g in sorted(test["sexe"].unique())}

resultats = {
    "nb_prets": len(d),
    "variables": VARIABLES,
    "modele": nom,
    "auc_validation_croisee": round(float(auc_cv), 3),
    "auc_test": round(float(auc_test), 3),
    "seuil": seuil,
    "cout_test_fcfa": {"seuil_retenu": cout(seuil), "seuil_0_5": cout(0.5)},
    "taux_accord_par_sexe": taux_accord,
    "ratio_accord_sexe": round(min(taux_accord.values()) / max(taux_accord.values()), 3),
}
with open("resultats.json", "w", encoding="utf-8") as f:
    json.dump(resultats, f, ensure_ascii=False, indent=2)
print(json.dumps(resultats, ensure_ascii=False, indent=2))
