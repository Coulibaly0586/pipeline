> **Sur la carte** : la barrière de promotion. Plus aucun modèle n'arrive en production sans tests ni comparaison avec le champion.

## Ce qu'on teste en machine learning

Un test logiciel vérifie qu'une fonction donne **la** bonne réponse. Un modèle, lui, se trompe parfois par nature : on ne peut pas tester chaque prédiction. On teste autre chose, à trois niveaux :

| Niveau | La question | Exemples |
|---|---|---|
| **les données** | peut-on entraîner sur ce fichier ? | colonnes attendues, aucune valeur manquante, âges entre 18 et 75, taux de défaut plausible |
| **le code d'entraînement** | produit-il un modèle utile et stable ? | AUC minimale, bat nettement le hasard, deux entraînements identiques |
| **le comportement** | le modèle a-t-il du bon sens ? | à situation égale, un revenu trois fois plus haut ne doit pas augmenter le risque |

Les tests de données sont les plus rentables : un export mal fait (une colonne décalée, des âges négatifs) produit un modèle faux **sans aucune erreur**. Mieux vaut que la CI s'arrête avant d'entraîner.

Les tests de comportement (on parle aussi de tests **directionnels**) attrapent les modèles qui ont appris un artefact des données : ils vérifient que le modèle réagit dans le bon sens quand on change une seule variable.

## Les mêmes données pour comparer

Le chapitre 2 a comparé deux runs entraînés sur le même fichier. Mais demain, le candidat sera entraîné sur **plus** de données que le champion : leurs AUC de validation ne se compareront plus.

La règle : on évalue le candidat **et** le champion sur **un même jeu mis de côté**, que ni l'un ni l'autre n'a vu à l'entraînement : `donnees/evaluation.csv`.

## La barrière de promotion

Un nouveau modèle ne remplace le champion que s'il remplit deux conditions :

1. **un seuil absolu** : une AUC d'au moins 0,75. En dessous, le modèle n'est pas utile, même s'il n'y a pas encore de champion ;
2. **une marge sur le champion** : au moins +0,01 d'AUC. Une différence plus petite est du bruit : promouvoir pour +0,001, c'est prendre un risque pour rien.

```text
candidat v3 : AUC 0.5208 | champion v2 : AUC 0.8012
refusé : AUC sous le seuil de 0.75
```

Quand le candidat est promu, l'ancien champion reçoit l'alias `precedent` : le retour arrière est prêt avant même qu'on en ait besoin.

## Juger chaque segment

Une AUC globale peut monter pendant que celle d'un groupe de clients baisse. Un modèle qui progresse en moyenne mais se dégrade pour les agriculteurs leur refuse des prêts à tort : c'est une injustice pour eux, et un risque pour Kori.

La barrière calcule donc aussi l'AUC **par secteur d'activité**, et refuse un candidat qui :

- donne à un secteur une AUC sous 0,70 (presque au hasard pour ces clients) ;
- ou fait perdre plus de 0,03 d'AUC à un secteur par rapport au champion.

Seuls les secteurs d'au moins 100 prêts dans le jeu d'évaluation comptent. Sur 50 prêts, l'AUC d'un même modèle varie d'environ 0,05 d'un échantillon à l'autre : un écart de 0,03 n'y prouve rien. Les petits segments se surveillent dans la durée, pas sur un seul jeu.

C'est une première mesure d'**équité**. Pour les attributs protégés (le sexe, l'âge), la même logique s'applique avec d'autres métriques : le taux d'accord par groupe, ou le taux de bons clients refusés par groupe. Le sexe n'est pas dans les données de Kori, mais un modèle peut retrouver un attribut absent à travers d'autres variables, le secteur par exemple : on mesure, on ne suppose pas.

## La CI d'un modèle

Les trois étapes s'enchaînent, et chacune arrête tout si elle échoue :

```text
tests (données, code, comportement)  ->  entraînement (MLflow)  ->  promotion (si meilleur)
```

En local, `ci.sh` les enchaîne. Dans GitHub Actions, le même enchaînement se déclenche quand les données, le code d'entraînement ou les tests changent : les tests tournent sur chaque pull request, la promotion seulement sur `main`, avec l'adresse de MLflow dans un secret.

Une promotion refusée n'est pas une panne : c'est la barrière qui fait son travail. Rien ne change en production.

## Aller plus loin

Une barrière complète regarde aussi la **latence** et la **taille** du modèle, et la **calibration** (une probabilité de 0,3 doit correspondre à 30 % de défauts réels). Et avant de tout basculer, on peut faire tourner le candidat en parallèle sans qu'il décide (*shadow*), puis lui confier une petite part des demandes (*canary*), pour le juger sur de vraies demandes. Le chapitre 5 met en place le shadow.
