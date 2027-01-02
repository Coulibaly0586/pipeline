---
title: Mesurer l'équité
points: 40
checks:
  - name: "Le taux d'accord des femmes et des hommes est mesuré au seuil retenu : 0,802 et 0,793"
    run: |-
      ./py equite.py | grep -E '^(F|M) ' | tr -s ' ' | cut -d' ' -f3 | tr '\n' ' '
    expect:
      equals: "0.802 0.793"
  - name: "Le ratio des taux d'accord : 0,99 entre femmes et hommes, 0,85 entre secteurs"
    run: |-
      ./py equite.py | grep '^ratio'
    expect:
      equals: "ratio des taux d'accord (sexe) : 0.99\nratio des taux d'accord (secteur_activite) : 0.85"
hints:
  - "« KeyError: 'seuil' » ou « No such file: decision.yaml » : decision.yaml vient du chapitre 4, étape 2."
  - "Le ratio, c'est par_groupe[\"taux_accord\"].min() divisé par .max(), affiché avec deux décimales : f\"ratio des taux d'accord ({colonne}) : {ratio:.2f}\""
---

`equite.py` applique le modèle au jeu de test, au seuil retenu dans `decision.yaml`, et compare les taux d'accord par sexe, puis par secteur.

```python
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
    # à toi : afficher le ratio du plus petit au plus grand taux d'accord
    print()
```

```bash
cd ~/ml-bases
./py equite.py
```

**À toi.** Ajoute, pour chaque colonne, le **ratio** du plus petit au plus grand taux d'accord, au format `ratio des taux d'accord (sexe) : 0.99`. Puis lis les résultats :

- **par sexe** : 80,2 % d'accords pour les femmes, 79,3 % pour les hommes, un ratio de 0,99. Le modèle ne lit pas le sexe, et le secteur ne le fait pas revenir : l'écart est négligeable.
- **par secteur** : de 73 % (élevage) à 86 % (commerce), un ratio de 0,85, au-dessus de 0,8. L'écart suit en partie le risque réel (l'élevage et l'agriculture ont plus de défauts), mais pas entièrement : le transport, qui a le moins de défauts (13,5 %), n'a que 78 % d'accords. À signaler dans la fiche du modèle, et à surveiller.

Ces chiffres portent sur 1 000 prêts : l'élevage n'en compte que 52, son taux d'accord est donc peu précis.
