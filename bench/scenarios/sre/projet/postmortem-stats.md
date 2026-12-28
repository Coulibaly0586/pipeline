# Post-mortem : exercice de panne sur stats

## Résumé
Exercice prévu (game day) : le mode chaos de stats a produit 50 % d'erreurs. L'astreinte de l'équipe stats a été prévenue, et a réglé la panne avec la fiche stats-erreurs.

## Impact
Durée : DUREE min
Requêtes en erreur : ERREURS
Utilisateurs touchés : aucun en vrai (exercice) ; tous ceux de stats si la panne avait été réelle.

## Chronologie
- HEURE Mode chaos activé sur stats (début de l'exercice).
- HEURE Alerte StatsErreurs reçue sur le canal stats, pas sur celui de Mémo.
- HEURE Fiche stats-erreurs suivie : le mode chaos est actif.
- HEURE Mode chaos désactivé.
- HEURE Alerte StatsErreurs résolue.

## Cause racine
- stats renvoyait des erreurs. Pourquoi ?
- Le mode chaos était actif. Pourquoi ?
- C'était l'exercice prévu. Pourquoi l'exercice ?
- Vérifier que l'astreinte de stats est bien séparée de celle de Mémo. Pourquoi ?
- Une alerte mal routée réveillerait la mauvaise équipe.

## Ce qui a bien marché
- L'alerte est arrivée sur le canal stats, et seulement là.
- La fiche donnait la bonne remédiation du premier coup.

## Ce qui a moins bien marché
- Aucune alerte ne signale qu'un mode chaos reste actif après un exercice.

## Actions
| Action | Responsable | Échéance |
|---|---|---|
| Une alerte StatsChaosActif, gravité avertissement | Équipe stats | 2027-01-20 |
| Un exercice de panne sur stats chaque trimestre | Équipe stats | 2027-03-31 |
