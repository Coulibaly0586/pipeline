## Un modèle qui se dégrade sans rien casser

Une API classique tombe en panne franchement : des erreurs 500, un temps de réponse qui explose. Un modèle, lui, peut se dégrader **en silence** : l'API répond en 100 ms, code 200, avec des probabilités de plus en plus fausses. Aucune alerte classique ne le voit.

On surveille donc quatre choses, de la plus simple à la plus tardive :

| Quoi | Question | Disponible |
|---|---|---|
| **le service** | l'API répond-elle, assez vite ? | tout de suite |
| **les décisions** | le taux de refus change-t-il ? | tout de suite |
| **les entrées** | les clients ressemblent-ils encore à ceux de l'entraînement ? | tout de suite |
| **la performance** | le modèle se trompe-t-il davantage ? | des **semaines** plus tard |

La performance réelle est la vraie question, mais la réponse arrive tard : on ne sait si un prêt est remboursé qu'à son échéance. En attendant, on surveille ce qu'on voit tout de suite, les décisions et les entrées, comme **signaux d'alerte précoces**.

## Les métriques du modèle

L'API expose à Prometheus, à côté des métriques habituelles :

```text
kori_predictions_total{decision="refus"}   le nombre de décisions, par type
kori_prediction_secondes                   la durée de chaque prédiction (histogramme)
kori_modele_version                        la version servie (pratique sur un graphique : on voit quand elle change)
```

Et une alerte sur la **part de refus** :

```text
sum(rate(kori_predictions_total{decision="refus"}[5m])) / sum(rate(kori_predictions_total[5m])) > 0.2
```

En temps normal, environ 15 % des demandes sont refusées. Si la part dépasse 20 % pendant deux minutes, quelque chose a changé : le modèle, ou les clients.

## Deux sortes de dérive

- **la dérive des données** (*data drift*) : les **entrées** changent. En saison sèche, les revenus des agriculteurs baissent et ils demandent plus. Le modèle juge des profils qu'il a peu vus.
- **la dérive du concept** (*concept drift*) : le **lien** entre les entrées et le résultat change. À revenu égal, un agriculteur rembourse moins bien en saison sèche, parce que la récolte n'est pas vendue. Le modèle applique une règle qui n'est plus vraie.

La dérive des données se mesure tout de suite, sur le journal. La dérive du concept ne se voit qu'avec les issues des prêts : c'est elle qui oblige à **réentraîner**.

## Mesurer la dérive : le PSI

Le **PSI** (*Population Stability Index*) compare la répartition d'une variable entre deux populations : l'entraînement (la référence) et la production (le courant).

1. On découpe la référence en 10 classes de même effectif (les déciles du revenu, par exemple).
2. On compte la part du courant qui tombe dans chaque classe.
3. On additionne, classe par classe : `(courant - référence) × ln(courant / référence)`.

Pour une variable catégorielle (le secteur d'activité), les classes sont les catégories.

| PSI | Lecture habituelle |
|---|---|
| moins de 0,1 | stable |
| de 0,1 à 0,2 | à surveiller |
| plus de 0,2 | dérive significative : enquêter |

```text
revenu_mensuel_fcfa     0.401  DÉRIVE
secteur_activite        0.184  ok
montant_pret_fcfa       0.107  ok
```

Le PSI dit **quelle** variable a bougé. C'est un point de départ d'enquête, pas une décision automatique : une dérive n'implique pas forcément un modèle faux, et un modèle peut se dégrader sans dérive visible des entrées (la dérive du concept).

> Des bibliothèques comme Evidently font ces calculs et des rapports complets. Ici, 60 lignes de pandas suffisent, et on voit ce qu'il y a dedans.
