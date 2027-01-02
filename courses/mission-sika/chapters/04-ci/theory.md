## Ce qui casse un modèle en production

Un modèle arrive rarement en production « mauvais » par hasard. Il y arrive parce qu'un export de données a changé de format, qu'une colonne est arrivée vide, qu'une modification anodine du code a inversé une étiquette, ou qu'un modèle moins bon a été promu un vendredi soir. Chacune de ces causes a sa parade automatique :

| Ce qui casse | La parade | Quand |
|---|---|---|
| Des données au mauvais format, vides, hors plage | **tests des données** | avant l'entraînement |
| Un code qui produit un modèle inutile | **tests du modèle** (une PR-AUC minimale, un comportement attendu) | avant l'entraînement |
| Un modèle correct, mais moins bon que celui en production | **la barrière** : candidat contre champion, sur les mêmes données | avant la promotion |
| Un modèle meilleur en moyenne, pire pour une partie des clients | **la barrière par segment** | avant la promotion |

## La barrière compare, sur les mêmes données

La PR-AUC de validation (calculée à l'entraînement) ne suffit pas pour décider : deux modèles entraînés sur des données différentes ont été validés sur des données différentes. La barrière évalue **le candidat et le champion sur le même fichier**, et ne promeut le candidat que s'il fait au moins aussi bien. Elle juge aussi **chaque canal** : un modèle qui progresse dans l'application mais recule de plusieurs points sur l'USSD pénaliserait les clients sans smartphone. Ce sont souvent les plus fragiles.

À la promotion, l'ancien champion reçoit l'alias **`precedent`** : le retour arrière est prêt avant même qu'on en ait besoin.

## La CI fait le travail, pas la mémoire

Une barrière qu'on oublie de lancer ne protège rien. Le workflow GitHub Actions l'exécute à chaque modification des données, du code ou des tests : les tests sur chaque branche, la promotion seulement sur `main`, et seulement si les tests passent. Le seuil est recalculé dans la foulée : un nouveau champion sans nouveau seuil, c'est un modèle qui décide avec le réglage d'un autre.
