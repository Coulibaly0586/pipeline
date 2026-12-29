# Migration de Mémo : compte rendu

## Ce qui a été fait
- Mémo tourne sur le cluster, dans le namespace noteo, déployé par Argo CD depuis le dépôt de l'équipe.
- Les notes des clients ont été migrées après l'arrêt de l'ancien serveur ; l'export est conservé.
- La version 2.1.0 a été déployée en pleine journée, par Git, sans coupure.

## Les chiffres
Notes migrées : NOTES
Erreurs pendant la mise à jour : ERREURS

## Les risques et la suite
- Les notes ne sont que sur le volume du nœud : mettre en place une sauvegarde régulière, et la tester.
- Un seul réplica (Mémo écrit dans un fichier) : une panne du nœud l'arrête. Une base de données lèverait cette limite.
- L'ancien serveur est arrêté mais conservé : le supprimer dans 15 jours si rien n'a été signalé.
