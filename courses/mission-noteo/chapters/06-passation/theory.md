## Une mission n'est finie que transmise

Le jour où tu pars en congé, quelqu'un d'autre doit pouvoir déployer, revenir en arrière et dépanner Mémo **sans t'appeler**. C'est le rôle de deux documents, pour deux lecteurs différents.

| Document | Lecteur | Il répond à |
|---|---|---|
| **README d'exploitation** | l'équipe, à 3 h du matin | « comment je fais ? » : des commandes, pas de l'histoire |
| **compte rendu** | Camille, et sa direction | « c'est fait ? avec quel résultat ? qu'est-ce qui reste ? » : des faits et des chiffres |

## Le README d'exploitation

Court, et testé : chaque commande a été lancée au moins une fois. Ses sections :

- **Architecture** : ce qui tourne où (le dépôt, Argo CD, le namespace, le volume) ;
- **Déployer une nouvelle version** : le commit à faire, et comment suivre le déploiement ;
- **Revenir en arrière** : `git revert`, et pourquoi pas `kubectl` ;
- **Les données** : où sont les notes, comment les sauvegarder et les restaurer ;
- **En cas de panne** : les premiers réflexes, dans l'ordre.

## Le compte rendu

Le compte rendu ne raconte pas la mission jour par jour : il dit ce qui a été **livré**, avec des **chiffres vérifiables** (le nombre de notes migrées, les erreurs pendant la mise à jour), et ce qui **reste à faire**. Un risque qu'on connaît et qu'on écrit est un risque géré ; un risque qu'on tait devient l'incident du mois prochain.
