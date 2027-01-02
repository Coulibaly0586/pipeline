# Fiche du modèle : risque de défaut des microcrédits de Kori

## Usage

Estimer, au moment d'une demande de prêt, la probabilité qu'elle finisse en défaut de remboursement. Le modèle **aide** l'agent de crédit : il signale les demandes risquées, l'agent décide, et le client refusé peut demander un réexamen par une personne.

Il n'est pas fait pour fixer le montant ou le taux d'un prêt, ni pour juger des demandes d'un autre type que les microcrédits de Kori.

## Données

4 025 prêts accordés par Kori sur un an (l'export `prets_bruts.csv`). Nettoyage :

- 25 doublons supprimés : 4 000 prêts ;
- un revenu de 11 800 000 F CFA (une faute de saisie) remplacé par une valeur manquante ;
- les 121 revenus manquants sont remplacés par la médiane, calculée sur l'entraînement seul.

Variables d'entrée : âge, revenu mensuel, montant, durée, nombre de prêts antérieurs, ville, secteur d'activité, groupe solidaire.

Variables écartées :

- `relance_envoyee` : une relance part **après** un retard de paiement. Elle n'existe pas au moment de la demande : avec elle, le modèle semblait excellent (AUC 0,96), et aurait échoué en production ;
- `sexe` : une donnée sensible, sur laquelle on ne décide pas d'un crédit. Elle est gardée à part, pour mesurer l'équité.

## Performance

Une régression logistique, choisie par validation croisée face à un arbre de décision (AUC 0,774 contre 0,686).

Sur 1 000 prêts de test, mis de côté dès le départ : **AUC de 0,81**. Concrètement, face à un prêt qui finira en défaut et à un prêt qui sera remboursé, le modèle donne le risque le plus élevé au premier 8 fois sur 10. Le hasard ferait 5 sur 10.

Les variables qui comptent le plus : la durée, le montant et le revenu, qui font le poids de la mensualité dans le budget du client.

## Seuil

Une demande est signalée à partir de 30 % de risque. Ce seuil minimise le coût des erreurs, avec les estimations de la direction : 300 000 F CFA par défaut manqué, 80 000 F CFA par bon client refusé.

Sur les 1 000 prêts de test, il signale 20 % des demandes. Coût des erreurs : 29,8 millions de F CFA, contre 43,5 millions au seuil par défaut de 0,5.

Si ces coûts changent, le seuil doit être recalculé.

## Équité

Par sexe, au seuil de 0,30 : 80,2 % d'accords pour les femmes, 79,3 % pour les hommes. Ratio de **0,99**, loin du seuil d'alerte de 0,8.

Par secteur : de 73 % d'accords (élevage) à 86 % (commerce), un ratio de 0,85. L'écart suit en partie le risque réel, mais pas entièrement : le transport a le moins de défauts et seulement 78 % d'accords. À surveiller, d'autant que le secteur est lié au sexe (la restauration compte 93 % de femmes, le transport 90 % d'hommes).

## Limites

- Un an de données : une mauvaise saison, une crise, un nouveau produit sortent de ce que le modèle connaît.
- Le modèle n'a appris que sur des prêts **accordés** : il ne sait rien des demandes refusées par le passé.
- Les coûts des erreurs sont des estimations.
- L'élevage compte 52 prêts de test : ses chiffres sont peu précis.
- Non vérifié : l'équité selon l'âge ou la ville, et la stabilité du modèle dans le temps (à suivre une fois en production : voir le cours MLOps).
