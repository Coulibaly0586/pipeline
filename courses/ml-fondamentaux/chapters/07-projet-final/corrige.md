Une solution possible : celle du banc d'essai, appliquée et vérifiée automatiquement à chaque modification du cours. La tienne peut être différente et tout aussi juste : ce sont les vérifications qui comptent.

## Les choix importants

- Le script part de l'export brut et refait le nettoyage lui-même : aucun fichier intermédiaire à maintenir.
- La liste des variables est écrite une fois, sans `sexe` ni `relance_envoyee` : le sexe ne sert qu'à l'audit, après la prédiction.
- Le choix entre la logistique et l'arbre se fait en validation croisée sur l'entraînement ; le test ne sert qu'une fois, à la fin.
- Une graine partout et des valeurs arrondies : deux lancements écrivent exactement le même `resultats.json`.
- La fiche traduit l'AUC pour la direction, et dit ce qui n'a pas été vérifié.

## Les fichiers

`modele_kori.py` :

```python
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
```

`FICHE_MODELE.md` :

```markdown
# Fiche du modèle : risque de défaut des microcrédits de Kori

## Usage

Estimer, au moment d'une demande de prêt, la probabilité qu'elle finisse en défaut de remboursement. Le modèle **aide** l'agent de crédit : il signale les demandes risquées, l'agent décide, et le client refusé peut demander un réexamen par une personne.

Il n'est pas fait pour fixer le montant ou le taux d'un prêt, ni pour juger des demandes d'un autre type que les microcrédits de Kori.

## Données

4 025 prêts accordés par Kori sur un an (l'export `prets_bruts.csv`). Nettoyage :

- 25 doublons supprimés : 4 000 prêts ;
- un revenu de 11 800 000 F CFA (une faute de saisie) remplacé par une valeur manquante ;
- les 121 revenus manquants sont remplacés par la médiane, calculée sur l'entraînement seul.

Variables d'entrée : âge, revenu mensuel, montant, durée, nombre de prêts antérieurs, ville, secteur d'activité, groupe solidaire.

Variables écartées :

- `relance_envoyee` : une relance part **après** un retard de paiement. Elle n'existe pas au moment de la demande : avec elle, le modèle semblait excellent (AUC 0,96), et aurait échoué en production ;
- `sexe` : une donnée sensible, sur laquelle on ne décide pas d'un crédit. Elle est gardée à part, pour mesurer l'équité.

## Performance

Une régression logistique, choisie par validation croisée face à un arbre de décision (AUC 0,774 contre 0,686).

Sur 1 000 prêts de test, mis de côté dès le départ : **AUC de 0,81**. Concrètement, face à un prêt qui finira en défaut et à un prêt qui sera remboursé, le modèle donne le risque le plus élevé au premier 8 fois sur 10. Le hasard ferait 5 sur 10.

Les variables qui comptent le plus : la durée, le montant et le revenu, qui font le poids de la mensualité dans le budget du client.

## Seuil

Une demande est signalée à partir de 30 % de risque. Ce seuil minimise le coût des erreurs, avec les estimations de la direction : 300 000 F CFA par défaut manqué, 80 000 F CFA par bon client refusé.

Sur les 1 000 prêts de test, il signale 20 % des demandes. Coût des erreurs : 29,8 millions de F CFA, contre 43,5 millions au seuil par défaut de 0,5.

Si ces coûts changent, le seuil doit être recalculé.

## Équité

Par sexe, au seuil de 0,30 : 80,2 % d'accords pour les femmes, 79,3 % pour les hommes. Ratio de **0,99**, loin du seuil d'alerte de 0,8.

Par secteur : de 73 % d'accords (élevage) à 86 % (commerce), un ratio de 0,85. L'écart suit en partie le risque réel, mais pas entièrement : le transport a le moins de défauts et seulement 78 % d'accords. À surveiller, d'autant que le secteur est lié au sexe (la restauration compte 93 % de femmes, le transport 90 % d'hommes).

## Limites

- Un an de données : une mauvaise saison, une crise, un nouveau produit sortent de ce que le modèle connaît.
- Le modèle n'a appris que sur des prêts **accordés** : il ne sait rien des demandes refusées par le passé.
- Les coûts des erreurs sont des estimations.
- L'élevage compte 52 prêts de test : ses chiffres sont peu précis.
- Non vérifié : l'équité selon l'âge ou la ville, et la stabilité du modèle dans le temps (à suivre une fois en production : voir le cours MLOps).
```
