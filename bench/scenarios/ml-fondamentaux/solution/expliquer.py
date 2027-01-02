"""Quelles variables comptent pour le modèle ?"""
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression

from commun import CIBLE, VARIABLES, charger, construire

entrainement, test = charger()
modele = construire(LogisticRegression(max_iter=1000)).fit(entrainement[VARIABLES], entrainement[CIBLE])

# Mélanger une variable au hasard, et mesurer combien l'AUC baisse : plus elle baisse, plus la variable compte.
resultat = permutation_importance(modele, test[VARIABLES], test[CIBLE], scoring="roc_auc", n_repeats=10, random_state=42)
importance = pd.Series(resultat.importances_mean, index=VARIABLES).sort_values(ascending=False)
print("perte d'AUC quand on mélange la variable :")
for variable, perte in importance.items():
    print(f"  {variable:20} {perte:.3f}")
