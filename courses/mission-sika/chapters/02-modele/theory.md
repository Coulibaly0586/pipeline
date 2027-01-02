## Le registre, mémoire du projet

Au jalon 1, tu as figé les données. Ici, tu figes tout le reste : l'environnement (une image Docker aux versions exactes), le code (Git), et chaque essai (MLflow). La règle est simple : **chaque modèle enregistré doit pouvoir répondre à « d'où viens-tu ? »** : quelles données (leur empreinte), quel algorithme, quelle graine, quelle métrique.

Le registre MLflow garde toutes les versions du modèle `detection-fraude`. Un **alias** (`champion`) désigne celle qui est en production : l'API ne connaît jamais un numéro de version, seulement l'alias. Changer de modèle, c'est déplacer l'alias ; revenir en arrière aussi.

## Comparer sur la bonne métrique

Avec 1,5 % de fraudes, on compare les modèles sur la **PR-AUC**. Elle résume la courbe précision-rappel : pour chaque seuil possible, quelle part des transactions bloquées sont vraiment des fraudes (la précision), et quelle part des fraudes sont bloquées (le rappel). Un modèle au hasard a une PR-AUC égale au taux de fraude, 0,015. Méfie-toi des intuitions : le modèle le plus sophistiqué n'est pas toujours le meilleur. Sur des données simples, une régression logistique bat souvent un boosting mal réglé. **On mesure, on ne suppose pas.**

## Le seuil est une décision métier

Le modèle donne un **score** entre 0 et 1. La décision (bloquer ou laisser) dépend d'un **seuil** : au-dessus, on bloque. Le laisser à 0,5 « parce que c'est le défaut » suppose que les deux erreurs coûtent la même chose. Ici, c'est faux : une fraude manquée coûte en moyenne bien plus qu'un blocage à tort, il est donc rentable de bloquer dès un score plus bas.

Le bon seuil minimise ce que coûtent les erreurs :

```text
coût(seuil) = somme des montants des fraudes laissées passer
            + 5 000 F CFA × nombre de transactions honnêtes bloquées
```

On calcule ce coût pour chaque seuil possible, sur des données que le modèle n'a jamais vues (`evaluation.csv`), et on garde le moins cher… **parmi ceux que l'équipe peut absorber** : au plus 5 % de transactions bloquées. C'est une contrainte opérationnelle, aussi réelle que le coût. Le seuil, son coût et le modèle pour lequel il a été calculé vont dans un fichier versionné, `decision.yaml` : un seuil n'a de sens que pour **un** modèle, il faut le recalculer à chaque changement de champion.
