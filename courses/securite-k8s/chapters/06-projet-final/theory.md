## La demande

Une nouvelle équipe arrive sur le cluster : **paiement**. Ses données sont sensibles, et l'équipe sécurité (toi) prépare son espace avant qu'elle ne déploie quoi que ce soit. Pour valider le dispositif, tu déploies toi-même leur premier service : une instance de Mémo (`memo:2.0.0`, déjà chargée dans le cluster `secu`).

| | Ce que tu prépares |
|---|---|
| namespace | `paiement`, niveau **restricted** imposé |
| application | Deployment et Service **`paiement`** (Mémo, port 8080 ; données dans `/app/data`) |
| compte de l'application | `paiement`, **sans** jeton monté |
| politique | `paiement-lecture-seule` : tout conteneur du namespace doit avoir un système de fichiers **en lecture seule** |
| réseau | personne n'entre dans le namespace, **sauf** depuis le namespace lui-même |
| compte de déploiement | `deployeur` : gère les Deployments de `paiement`, **rien d'autre** |

## Les règles du jeu

- Aucune commande n'est donnée : tout a été vu dans les chapitres 1 à 4, et la NetworkPolicy dans le cours Kubernetes (chapitre 7).
- Les vérifications regardent le **résultat** dans le cluster `secu`.
- Le namespace `memo` et ses politiques ne bougent pas.

| Exigence | Chapitre |
|---|---|
| Pod Security Admission, conteneur verrouillé | 1 |
| compte de service, RBAC, `auth can-i` | 2 |
| ValidatingPolicy Kyverno, dry-run | 3 |
| registres, images | 4 |
| NetworkPolicy | cours Kubernetes, chapitre 7 |

> 💡 Pour un portfolio : un tableau « menace → mesure → preuve » (le test qui la démontre) pour chaque ligne ci-dessus. C'est exactement ce qu'un auditeur te demandera.
