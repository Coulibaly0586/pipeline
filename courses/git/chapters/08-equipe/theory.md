## Le flux d'une pull request

Dans une équipe, personne ne pousse directement sur `main`. Le flux le plus répandu (*GitHub flow*) :

1. une branche par sujet, partie de `main` à jour ;
2. des commits, puis `git push -u origin ma-branche` ;
3. une **pull request** sur GitHub : la CI lance les tests, un collègue relit ;
4. fusion dans `main` (souvent avec un commit de fusion, `--no-ff`, qui garde la trace de la PR), puis suppression de la branche.

`main` est protégée : pas de push direct, une relecture et une CI verte obligatoires. C'est exactement ainsi qu'est développée la plateforme Pipeline.

## Les versions : tags et SemVer

Un **tag** marque un commit précis, pour toujours : « la version 1.0.0, c'est celui-ci ». Un tag **annoté** (`git tag -a`) a un auteur, une date et un message ; c'est lui qu'on utilise pour une version. Les tags ne partent pas avec `git push` : il faut `git push origin v1.0.0`.

Le **versionnage sémantique** (SemVer) : `MAJEURE.MINEURE.CORRECTIF`.

| Changement | Exemple | Nouvelle version |
|---|---|---|
| correction de bug | une note vide plantait | 1.0.**1** |
| fonctionnalité compatible | nouvelle commande | 1.**1**.0 |
| changement incompatible | format du carnet modifié | **2**.0.0 |

## Mettre de côté : stash

Une urgence arrive au milieu d'une modification non terminée : `git stash` range les changements non commités et remet le dossier propre ; `git stash pop` les ressort plus tard, sur la même branche ou une autre.
