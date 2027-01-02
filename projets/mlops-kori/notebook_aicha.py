# Export du notebook « risque_credit_v3_FINAL(2).ipynb » d'Aïcha, data scientist chez Kori.
# Il fonctionne sur son ordinateur. Ton travail : en faire un entraînement reproductible.
#
# Lancer (dans l'image d'entraînement) : python notebook_aicha.py

# %% [cellule 1]
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

# %% [cellule 2]
df = pd.read_csv("donnees/prets.csv")
df.head()

# %% [cellule 4]   (la cellule 3 a été supprimée)
df = pd.get_dummies(df, columns=["ville", "secteur_activite", "groupe_solidaire"])
X = df.drop(columns=["defaut", "id_pret"])
y = df["defaut"]

# %% [cellule 5]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

# %% [cellule 7]   (relancée plusieurs fois en changeant n_estimators)
modele = RandomForestClassifier(n_estimators=200, max_depth=6)
modele.fit(X_train, y_train)

# %% [cellule 8]
print("AUC :", round(roc_auc_score(y_test, modele.predict_proba(X_test)[:, 1]), 4))

# %% [cellule 9]
import pickle
pickle.dump(modele, open("modele_final_v3_ok.pkl", "wb"))
