## La cible, d'abord en petit

En entreprise, on ne découvre pas le cluster de production le jour de la bascule : on répète sur un environnement qui lui ressemble. Ici, le cluster de Notéo est un cluster **kind** (Kubernetes dans Docker), avec la même forme que la production : un nœud de **contrôle** (l'API, l'ordonnanceur) et un nœud de **travail**, où tournent les applications.

| Exigence de l'équipe plateforme | Pourquoi |
|---|---|
| un nœud de contrôle **et** un nœud de travail | comme en production : les applications ne tournent pas sur le plan de contrôle |
| le cluster s'appelle `noteo` | les scripts de l'équipe utilisent le contexte `kind-noteo` |
| le port **8095** de la machine mène au NodePort **30095** | c'est l'adresse que les tests et la supervision interrogent |

## Les outils, en versions fixes

Les mêmes versions que dans les cours (kind 0.33, kubectl 1.37, Helm 4.3), installées avec leur somme de contrôle. Une équipe fixe ses versions : un outil qui change sans prévenir casse les scripts de tout le monde.

## L'image

Pas de registre d'images pour l'instant chez Notéo : l'image se construit depuis le code de l'existant (`ancien/app`) et se **charge** directement dans les nœuds du cluster (`kind load`). Son nom est `memo:2.0.0` : la version qui tourne aujourd'hui en production, rien de plus, rien de moins.

> 💡 Une étiquette `latest` serait une mauvaise idée : Kubernetes ne saurait pas quelle image il fait tourner, et `imagePullPolicy` irait la chercher sur Internet.
