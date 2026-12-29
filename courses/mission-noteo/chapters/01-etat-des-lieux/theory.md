## On ne migre pas ce qu'on ne connaît pas

La tentation, c'est d'ouvrir un éditeur et d'écrire des manifestes Kubernetes tout de suite. En entreprise, la première journée d'une migration se passe à **regarder** : une application qui tourne depuis deux ans a toujours une surprise (un volume oublié, une variable d'environnement posée à la main, un port ouvert « temporairement »).

Une équipe expérimentée commence par un **état des lieux**, court et factuel, qui répond à cinq questions :

| Question | Où regarder |
|---|---|
| **Quels composants ?** Combien de conteneurs, quelle image, construite comment ? | `compose.yaml`, `Dockerfile` |
| **Où sont les données ?** Un volume, une base, des fichiers ? Combien ? | `docker volume ls`, `docker compose exec … ls`, l'API elle-même |
| **Quelle configuration ?** Variables d'environnement, fichiers montés, secrets ? | `environment:`, `docker inspect` |
| **Comment est-ce exposé ?** Ports, adresse d'écoute, sondes de santé ? | `ports:`, `HEALTHCHECK`, `/sante` |
| **Qu'est-ce qui peut mal tourner ?** | tout ce qui précède, avec un œil pessimiste |

## Les risques, écrits d'avance

La section la plus utile de l'état des lieux est celle des **risques** : la perte de données pendant le transfert, une coupure au moment de la bascule, un droit d'écriture qui manque dans le nouveau stockage… Les écrire avant, c'est se donner une liste de contrôle pour la bascule, et c'est ce que Camille lira en premier.

## La production, sur ta machine

Pour cette mission, « l'ancien serveur », c'est ta machine : tu y fais tourner Mémo exactement comme en production (son `compose.yaml` d'origine), avec des notes de clients. Ce sont **ces** notes qu'il faudra retrouver, toutes, sur le cluster.
