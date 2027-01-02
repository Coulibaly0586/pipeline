> **Sur la carte** : la surveillance. On voit ce que le modèle décide, ce que les clients deviennent, et, quand les issues arrivent, s'il se trompe.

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

## Observer un candidat : shadow et canary

Un candidat qui a passé la barrière n'a été jugé que sur un jeu mis de côté. Deux façons de le juger sur de **vraies demandes**, du plus prudent au plus engageant :

| Stratégie | Le candidat… | Le risque pour les clients |
|---|---|---|
| **shadow** (en ombre) | note chaque demande en parallèle ; sa réponse est journalisée, jamais renvoyée | aucun |
| **canary** | décide vraiment, pour une petite part des demandes (5 %, puis 25 %…) | limité à cette part |
| **bascule complète** | remplace le champion, l'ancien reste prêt pour le retour arrière | tous, mais réversible en une commande |

On compare ensuite, sur les mêmes demandes : les décisions divergent-elles ? le candidat refuse-t-il beaucoup plus ? Une divergence n'est pas forcément une erreur, mais elle doit s'expliquer avant la promotion.

## La vraie performance : rapprocher les décisions des issues

Quand les issues des prêts arrivent, on rapproche chaque décision du journal (par `id_pret`) de ce qui s'est vraiment passé. Deux mesures, qui ne disent pas la même chose :

- **l'AUC réelle** : le modèle classe-t-il encore bien les clients entre eux ?
- **la calibration** : quand le modèle annonce 20 % de défauts, y en a-t-il vraiment 20 % ? On compare la probabilité moyenne annoncée au taux de défaut réel.

Un modèle peut garder une bonne AUC et perdre sa calibration : il classe bien, mais sous-estime le risque de **tout le monde**. Avec un seuil fixe, il accorde alors trop de prêts. C'est exactement ce que fait la saison sèche chez Kori, et ce que l'AUC seule ne montre pas.

Ces mesures arrivent en retard (des semaines, ici des mois) : c'est pour cela qu'on surveille aussi les signaux précoces. Les deux se complètent.

## Tout réunir dans un tableau de bord

En production, ces chiffres vont au même endroit : un tableau de bord Grafana, branché sur Prometheus, avec le taux de refus, la latence, la version servie, le PSI de chaque variable (calculé par une tâche planifiée et exporté comme métrique), l'AUC réelle et l'écart de calibration. Une alerte par signal, chacune avec son runbook. Le cours *Observabilité* montre comment monter ce tableau de bord ; ici, le plus important est de savoir **quoi** y mettre.
