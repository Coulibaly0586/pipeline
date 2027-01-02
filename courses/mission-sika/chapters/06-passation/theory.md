## Un projet n'est fini que quand il peut vivre sans toi

Tout ce que tu as construit repose sur des gestes que tu connais : quel script lancer, dans quel ordre, avec quelles données, et quoi faire quand l'alerte tombe à 3 heures du matin. Tant que ces gestes ne sont écrits nulle part, le projet dépend d'une personne. La passation transforme ce savoir en documents.

## Trois documents, trois lecteurs

| Document | Lecteur | Il répond à |
|---|---|---|
| **Runbook** | l'équipe d'exploitation, d'astreinte | « Que dois-je taper ? » : démarrer, réentraîner, revenir en arrière, réagir à chaque alerte |
| **Fiche modèle** (*model card*) | l'équipe fraude, l'audit, le successeur | « Que vaut ce modèle, et pour quoi ne pas l'utiliser ? » |
| **Compte rendu** | Awa, la direction | « Qu'avons-nous gagné, qu'est-ce qui reste à faire ? » |

## La fiche modèle

Proposée par des chercheurs de Google en 2019, la fiche modèle est devenue un standard : les grandes plateformes de modèles en publient une pour chaque modèle, et le règlement européen sur l'IA exige une documentation du même esprit pour les systèmes à haut risque. Elle tient en une page :

- **l'usage prévu**, et les usages à proscrire (ce modèle de fraude ne doit pas servir à noter la solvabilité d'un client) ;
- **les données** d'entraînement : lesquelles, leur période, leur empreinte ;
- **la performance**, sur quelles données, avec quelle métrique, globalement et par segment ;
- **les limites** connues : ce que le modèle rate, les situations qu'il n'a jamais vues ;
- **la décision** : le seuil, et comment il a été choisi.

Ses limites sont la partie la plus précieuse : c'est elle qui évite qu'on demande au modèle ce qu'il ne sait pas faire.

## Un compte rendu chiffré

Awa n'a pas besoin de savoir ce qu'est un boosting. Elle a besoin de savoir combien de fraudes le modèle arrête, combien il coûte en clients bloqués à tort, ce qui s'est passé pendant la campagne (en F CFA), et ce que tu recommandes pour la suite. Chaque affirmation, un chiffre ; chaque chiffre, d'où il vient.
