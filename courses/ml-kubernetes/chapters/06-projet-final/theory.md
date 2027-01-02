## Le cahier des charges

Jusqu'ici, tu as livré avec `kubectl apply`, depuis ton poste. Kori n'en veut plus :

- **Git décide** : ce qui tourne est ce qui est sur la branche `main`. Personne ne lance plus `kubectl apply` ;
- **chaque modèle livré est un commit** : on sait qui, quand et pourquoi ;
- **le canari garde la main** : un commit ne suffit pas, le modèle doit réussir son analyse ;
- **revenir en arrière est un commit aussi** : `git revert` ;
- **l'équipe sait faire sans toi** : un runbook d'une page.

## Qui fait quoi

| Acteur | Son rôle |
|---|---|
| MLflow | d'où vient chaque version, et ce qu'elle vaut hors ligne |
| Git | quelle version doit tourner |
| Argo CD | amener le cluster à l'état décrit par Git |
| Argo Rollouts | faire passer le canari, et l'arrêter s'il est mauvais |
| Prometheus | les mesures qui permettent d'en juger |

Un point délicat : quand un canari échoue, Rollouts protège les clients, mais **Git demande toujours le mauvais modèle**. Argo CD affiche l'application `Degraded` : c'est le signal qu'il faut un `git revert`. Tant qu'il n'est pas fait, le prochain commit, même sans rapport, relancerait une livraison avec ce modèle.

## Avant de commencer

- Argo CD s'installe ici en version « core » : sans interface ni comptes, pour économiser la mémoire. On lui parle avec `kubectl`.
- Le dépôt Git est un petit serveur SSH dans un conteneur, comme dans le cours GitOps.
- Argo CD n'applique que le dossier `k8s/`. Les entraînements ponctuels (`entrainement/`, `charge/`) restent en dehors : ce sont des actions, pas un état.
- Ni le nombre de pods du Rollout ni celui du Deployment ne sont dans Git : le HPA et Rollouts en décident, et Argo CD n'a donc rien à corriger.
