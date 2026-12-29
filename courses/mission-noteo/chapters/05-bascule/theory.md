## L'ordre de la bascule

Une migration de données tient en une règle : **pendant la copie, personne n'écrit**. Sinon, une note ajoutée entre l'export et l'import est perdue. L'ordre d'une équipe prudente :

1. **geler** l'ancien : arrêter l'ancien Mémo (en production, on prévient les utilisateurs, ou on passe en lecture seule) ;
2. **exporter** les données, et garder l'export comme preuve et comme filet de sécurité ;
3. **importer** dans la nouvelle cible ;
4. **vérifier** : même nombre de notes, même contenu, et la nouvelle cible répond ;
5. seulement alors, déclarer la bascule faite. L'ancien reste **arrêté mais conservé** (son volume aussi) quelques jours : c'est le retour arrière.

## Une mise à jour sans coupure

Pendant une mise à jour progressive, Kubernetes démarre le nouveau pod, attend qu'il soit **prêt** (sonde de disponibilité), puis arrête l'ancien. Deux détails font la différence entre « presque sans coupure » et « zéro erreur » :

| Réglage | Rôle |
|---|---|
| `maxUnavailable: 0` (et `maxSurge: 1`) | jamais moins de pods prêts que demandé : le nouveau arrive **avant** que l'ancien parte |
| un `preStop` qui patiente quelques secondes | quand l'ancien pod est retiré du Service, la nouvelle liste met un instant à atteindre tous les nœuds : pendant ce temps, il doit encore répondre |

Un piège classique : le `preStop` qui compte est celui de l'**ancien** pod, celui qui s'arrête. La première mise à jour qui l'ajoute ne peut donc pas en profiter : on déploie le réglage d'abord, la nouvelle version ensuite.

## Mesurer, pas supposer

« Ça n'a pas coupé » ne vaut rien sans mesure. Pendant la mise à jour, un petit client interroge Mémo plusieurs fois par seconde et note chaque code de réponse : zéro erreur sur des centaines de requêtes, c'est un chiffre qu'on peut mettre dans un compte rendu.
