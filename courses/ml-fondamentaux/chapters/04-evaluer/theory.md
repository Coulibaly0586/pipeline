## Entraînement et test

Un modèle s'évalue sur des prêts qu'il **n'a jamais vus**. Sinon, c'est comme noter un élève sur les exercices corrigés en classe : il peut les avoir appris par cœur.

On coupe donc les données en deux, **une fois pour toutes** :

- **l'entraînement** (75 %, 3 000 prêts) : le modèle y apprend ;
- **le test** (25 %, 1 000 prêts) : on y mesure, à la toute fin. On ne s'en sert pour aucune décision : ni choisir les variables, ni régler le modèle. Sinon, il cesse de représenter l'avenir.

Deux précautions : `stratify` garde la même proportion de défauts (17 %) dans les deux parts, et `random_state=42` refait toujours la même coupe, pour que les résultats soient reproductibles.

## Le pipeline

Un `Pipeline` scikit-learn enchaîne la préparation (imputation, mise à l'échelle, encodage) et le modèle. Tout s'apprend avec `fit` sur l'entraînement seul (la médiane des revenus, les moyennes de la mise à l'échelle, les secteurs connus), puis s'applique tel quel au test avec `predict`. C'est la garantie qu'aucune information du test ne fuit dans l'entraînement.

## Toujours une référence

Avant de féliciter un modèle, on le compare à une **référence naïve**. Ici, `DummyClassifier` prédit toujours la réponse la plus fréquente : « ce prêt sera remboursé ». Comme 83 % des prêts le sont, il a raison 83 fois sur 100… et ne repère **aucun** défaut. Un modèle qui ne bat pas nettement la référence ne sert à rien.

## La matrice de confusion

| | prédit : remboursé | prédit : défaut |
|---|---|---|
| **vraiment remboursé** | vrai négatif | **fausse alerte** (un bon client refusé) |
| **vraiment en défaut** | **défaut manqué** (de l'argent perdu) | vrai positif |

Trois mesures en découlent :

- **l'exactitude** (*accuracy*) : la part de bonnes réponses. Trompeuse quand une classe domine : la référence a 0,83 sans rien faire.
- **la précision** : parmi les prêts signalés comme risqués, combien le sont vraiment. *Quand le modèle alerte, a-t-il raison ?*
- **le rappel** : parmi les vrais défauts, combien le modèle en repère. *Combien de défauts laisse-t-il passer ?*

## Probabilités, seuil et AUC

Un modèle de classification donne une **probabilité** (ce prêt a 23 % de risque de défaut). C'est nous qui choisissons le **seuil** au-delà duquel on refuse. Le seuil de 0,5, par défaut, n'a rien de naturel : baisser le seuil repère plus de défauts (le rappel monte) mais refuse plus de bons clients (la précision baisse).

L'**AUC** (l'aire sous la courbe ROC) mesure la qualité du classement, **indépendamment du seuil** : c'est la probabilité qu'un prêt en défaut, tiré au hasard, reçoive un risque plus élevé qu'un prêt remboursé tiré au hasard. 0,5 : le hasard. 1 : un classement parfait. 0,8 : un bon modèle sur ce genre de données.

## Choisir le seuil d'après le coût

Les deux erreurs n'ont pas le même prix. Chez Kori, un défaut manqué coûte en moyenne 300 000 F CFA (la somme non remboursée) ; un bon client refusé, 80 000 F CFA (les intérêts perdus, et un client qui part à la concurrence). Le bon seuil est celui qui **minimise le coût total** : une décision métier, à prendre avec la direction, pas un réglage technique.
