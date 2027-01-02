"""Le modèle traite-t-il de la même façon les femmes et les hommes ?"""
import yaml
from sklearn.linear_model import LogisticRegression

from commun import CIBLE, VARIABLES, charger, construire

SEUIL = yaml.safe_load(open("decision.yaml"))["seuil"]

entrainement, test = charger()
modele = construire(LogisticRegression(max_iter=1000)).fit(entrainement[VARIABLES], entrainement[CIBLE])
test = test.assign(accorde=(modele.predict_proba(test[VARIABLES])[:, 1] < SEUIL).astype(int))

# Le modèle ne lit pas le sexe, mais on le mesure : c'est pour cela qu'on l'a gardé.
for colonne in ["sexe", "secteur_activite"]:
    par_groupe = test.groupby(colonne).agg(prets=("accorde", "size"), taux_accord=("accorde", "mean"), taux_defaut=(CIBLE, "mean"))
    print(par_groupe.round(3))
    ecart = par_groupe["taux_accord"].max() - par_groupe["taux_accord"].min()
    print(f"écart de taux d'accord ({colonne}) : {100 * ecart:.1f} points")
    ratio = par_groupe["taux_accord"].min() / par_groupe["taux_accord"].max()
    print(f"ratio des taux d'accord ({colonne}) : {ratio:.2f}")
    print()
