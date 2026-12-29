## La démarche

Deux documents pour deux lecteurs : un README de commandes pour l'équipe, un compte rendu chiffré pour la responsable. Les chiffres viennent des vérifications et de la mesure, pas de la mémoire.

## Un compte rendu qui tient la route

```markdown
## Ce qui a été fait
- Mémo tourne sur le cluster, dans le namespace noteo, déployé par Argo CD depuis le dépôt de l'équipe.
- Les notes des clients ont été migrées après l'arrêt de l'ancien serveur, export conservé.
- La version 2.1.0 a été déployée en pleine journée, par Git.

## Les chiffres
Notes migrées : 6
Erreurs pendant la mise à jour : 0
(sur 300 requêtes mesurées pendant le déploiement)

## Les risques et la suite
- Les notes ne sont que sur le volume du nœud : mettre en place une sauvegarde régulière (et la tester).
- Mémo n'a qu'un réplica (il écrit dans un fichier) : une panne du nœud l'arrête. Passer à une base de données lèverait cette limite.
- L'ancien serveur est arrêté mais conservé : le supprimer dans 15 jours, si rien n'a été signalé.
```

## Les erreurs fréquentes

- **Un README qui raconte au lieu d'expliquer** : à 3 h du matin, on cherche une commande, pas un récit.
- **Des chiffres arrondis ou de mémoire** : « environ 6 notes », « quasiment pas d'erreur ». Un compte rendu se vérifie.
- **Taire les risques** pour faire bonne impression : le risque non dit devient l'incident que personne n'a vu venir.
