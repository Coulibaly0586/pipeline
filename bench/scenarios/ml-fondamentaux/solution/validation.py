"""Choisir la profondeur de l'arbre par validation croisée, sans toucher au test."""
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GridSearchCV, cross_val_score
from sklearn.tree import DecisionTreeClassifier

from commun import CIBLE, VARIABLES, charger, construire

entrainement, test = charger()
X, y = entrainement[VARIABLES], entrainement[CIBLE]

recherche = GridSearchCV(
    construire(DecisionTreeClassifier(random_state=42)),
    {"modele__max_depth": [2, 3, 4, 5, 6, 8, 12]},
    cv=5, scoring="roc_auc",
)
recherche.fit(X, y)
for profondeur, score in zip(recherche.cv_results_["param_modele__max_depth"], recherche.cv_results_["mean_test_score"]):
    print(f"arbre de profondeur {profondeur:2} : AUC en validation croisée {score:.3f}")
meilleure = recherche.best_params_["modele__max_depth"]
print(f"meilleure profondeur : {meilleure}")

logistique = cross_val_score(construire(LogisticRegression(max_iter=1000)), X, y, cv=5, scoring="roc_auc")
print(f"logistique : AUC en validation croisée {logistique.mean():.3f} (± {logistique.std():.3f})")

# à toi : le modèle retenu est le meilleur des deux en validation croisée.
#         Entraîne-le sur tout l'entraînement, puis affiche, une seule fois, son AUC sur le test :
#         print(f"modèle retenu : ... , AUC test {auc:.3f}")
retenu = construire(LogisticRegression(max_iter=1000)).fit(X, y)
print(f"modèle retenu : logistique, AUC test {roc_auc_score(test[CIBLE], retenu.predict_proba(test[VARIABLES])[:, 1]):.3f}")
