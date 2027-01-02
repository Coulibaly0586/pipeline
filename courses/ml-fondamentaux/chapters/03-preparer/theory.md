## Nettoyer

Trois problèmes reviennent dans presque tous les exports :

| Problème | Ici | Que faire |
|---|---|---|
| **doublons** | 25 prêts exportés deux fois | les supprimer : sinon le modèle les apprend deux fois, et un même prêt peut se retrouver à la fois dans l'entraînement et dans le test |
| **valeurs impossibles** | un revenu de 11 800 000 F CFA | les remplacer par une valeur manquante : mieux vaut « on ne sait pas » qu'une valeur fausse |
| **valeurs manquantes** | 121 revenus | les **imputer** (les remplacer par une estimation), ou supprimer les lignes |

Supprimer les lignes incomplètes est tentant, mais on perd des exemples, et parfois on déforme les données : si les revenus manquent surtout chez les agriculteurs, les supprimer retire des agriculteurs. On impute donc souvent par la **médiane**, robuste aux valeurs extrêmes.

Un détail qui compte : l'imputation se **calcule sur les données d'entraînement seulement**, puis s'applique au test. Sinon, la médiane utilise des informations du test, qui est censé représenter l'avenir. C'est pour cela qu'on la met **dans le pipeline** du modèle (chapitre 4), et pas dans le nettoyage.

## La fuite de données

Une **fuite** (*data leakage*), c'est une variable qui contient, directement ou non, la réponse, et qu'on ne connaîtra **pas** au moment de prédire.

Chez Kori, `relance_envoyee` dit si le client a reçu une relance. Une relance part **après** un retard de paiement : elle accompagne presque tous les prêts qui finissent en défaut. Un modèle qui la lit devient excellent… sur le papier. Le jour d'une nouvelle demande, personne n'a encore été relancé : la variable vaut toujours 0, et le modèle s'effondre.

Le signe d'alerte : **une performance trop belle pour être vraie**. Une AUC de 0,96 pour prédire le remboursement de microcrédits doit faire chercher une fuite, pas fêter. La question à poser pour chaque variable : *la connaîtrai-je au moment où je dois décider ?*

D'autres fuites classiques : une date de clôture du dossier, un identifiant attribué dans l'ordre des impayés, une moyenne calculée sur toutes les données (test compris).

## Les variables sensibles

`sexe` est une donnée personnelle **sensible**. Décider d'un crédit selon le sexe est une discrimination, interdite dans la plupart des pays. On ne la donne donc pas au modèle.

Mais on ne la jette pas : on la **garde à part pour l'audit**. C'est le seul moyen de vérifier, au chapitre 6, que le modèle ne traite pas différemment les femmes et les hommes. Retirer une variable ne suffit pas à rendre un modèle équitable : d'autres variables (le secteur d'activité, ici) peuvent lui être liées et la faire revenir par la bande.

## Préparer pour le modèle

Un modèle ne lit que des nombres. Deux transformations :

- **encoder les catégories** : `OneHotEncoder` transforme `secteur_activite` en six colonnes 0/1 (`secteur_Commerce`, `secteur_Agriculture`…). Numéroter les secteurs (1, 2, 3…) serait une erreur : le modèle croirait que l'élevage (6) est « plus grand » que le commerce (1).
- **mettre à l'échelle** les nombres : `StandardScaler` ramène chaque variable autour de 0, avec un écart-type de 1. Sans cela, le revenu (des centaines de milliers) écraserait le nombre de prêts antérieurs (de 0 à 8) dans certains modèles, comme la régression logistique.

Ces deux étapes, et l'imputation, se rangent dans un `Pipeline` avec le modèle : au chapitre suivant.
