## Apprendre ou retenir par cœur

Le but d'un modèle n'est pas de bien répondre sur les prêts qu'il connaît, mais sur **les prochains**. Cette capacité s'appelle la **généralisation**.

Un modèle trop souple finit par apprendre le **bruit** des données d'entraînement : les hasards, les exceptions, les coïncidences qui ne se répéteront pas. C'est le **surapprentissage** (*overfitting*). Son signe : un excellent score à l'entraînement, et un score médiocre en test.

L'inverse existe aussi : un modèle trop simple, qui ne capte même pas les tendances réelles, est mauvais partout. C'est le **sous-apprentissage**.

## L'arbre de décision

Un **arbre de décision** pose des questions en cascade : *le montant dépasse-t-il 400 000 F CFA ? la durée dépasse-t-elle 12 mois ?* Chaque feuille donne un taux de défaut. Il est facile à lire, mais sans limite, il pousse jusqu'à isoler chaque prêt dans sa propre feuille : il connaît alors l'entraînement par cœur (AUC de 1,0) et généralise mal.

Sa **profondeur maximale** (`max_depth`) règle sa souplesse. C'est un **hyperparamètre** : un réglage qu'on choisit avant l'entraînement, contrairement aux **paramètres** (les questions de l'arbre, les coefficients de la logistique), que le modèle apprend.

## La validation croisée

Pour choisir un hyperparamètre, il faut mesurer sur des données que le modèle n'a pas vues. Mais pas sur le test : il serait alors utilisé pour décider, et ne représenterait plus l'avenir.

La **validation croisée** (*cross-validation*) découpe **l'entraînement seul** en 5 parts. Le modèle apprend sur 4 parts et se mesure sur la cinquième, 5 fois de suite, chaque part servant une fois de mesure. La moyenne des 5 scores est une estimation fiable, et leur écart-type dit à quel point elle varie.

`GridSearchCV` fait cela pour chaque valeur d'une grille d'hyperparamètres, et retient la meilleure.

Le déroulé complet d'un projet :

1. couper entraînement et test, une fois ;
2. comparer les modèles et régler les hyperparamètres **par validation croisée sur l'entraînement** ;
3. entraîner le modèle retenu sur tout l'entraînement ;
4. le mesurer **une seule fois** sur le test. Ce chiffre est celui qu'on annonce.

## Simple n'est pas faible

Sur les prêts de Kori, la régression logistique bat l'arbre le mieux réglé. Ce n'est pas une exception : sur des données tabulaires de taille modeste, un modèle simple est souvent aussi bon qu'un modèle complexe, et il est plus facile à expliquer et à surveiller. Les modèles plus puissants (forêts aléatoires, *gradient boosting*, vus dans le cours MLOps) valent la peine quand ils gagnent **nettement**, en validation croisée.
