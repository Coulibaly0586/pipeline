# Compte rendu : la détection de fraude, de zéro à la production

## Ce qui est en place

- Un service de scoring appelé par la plateforme pour chaque transaction : il répond « bloquer » ou « laisser », et garde une trace de chaque décision.
- Un modèle traçable : chaque version connaît ses données (empreinte), son code et ses performances, dans le registre MLflow.
- Aucun modèle n'arrive en production sans passer les tests et la barrière (au moins aussi bon que le modèle en place, sur les mêmes données, sur l'USSD comme sur l'application).
- Une surveillance : une alerte sur le taux de blocage, et la mesure du rappel dès que les réclamations arrivent.

## La campagne

La campagne d'hameçonnage a piégé des clients dans l'application, le soir, avec des montants habituels : le modèle d'origine ne la reconnaissait pas. Sur le lot de la campagne, il n'arrêtait plus que 27 % des fraudes (0,27), contre 56 % une journée ordinaire, sans que le taux de blocage bouge : seule la mesure du rappel l'a révélé. Réentraîné avec 6 000 transactions étiquetées de la campagne, le nouveau modèle en arrête 55 % (0,55) sur le même lot.

## Les chiffres

- Fraudes manquées sur le lot de la campagne (3 000 transactions) : 1 906 900 F CFA avec l'ancien modèle, 1 134 900 F CFA avec le nouveau, soit 772 000 F CFA évités sur un seul lot.
- Taux de blocage avec le nouveau seuil : 4,9 % sur les transactions récentes qui ont servi à le choisir, mais 5,2 % sur le lot de la campagne (156 transactions sur 3 000), légèrement au-dessus de la limite de 5 % du service client. Une journée ordinaire reste à 3,4 %.
- Sur les transactions récentes, le nouveau modèle coûte 5,2 millions de F CFA d'erreurs (fraudes manquées et blocages à tort), contre 6,5 millions au seuil par défaut de 0,5.

## La suite

- Une confirmation par SMS pour les transactions du soir dans l'application : le modèle seul ne rattrapera pas les 45 % de fraudes restantes de la campagne.
- Recevoir les issues chaque semaine, et mesurer le rappel automatiquement (une tâche planifiée qui lance performance_reelle.py).
- Réentraîner chaque mois avec les transactions étiquetées du mois, par le workflow GitHub Actions.
- Ajouter des signaux absents aujourd'hui (changement de téléphone, de carte SIM), en accord avec le délégué à la protection des données.
