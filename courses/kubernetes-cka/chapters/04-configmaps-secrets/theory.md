## Une image, plusieurs environnements

La même image doit tourner en test et en production : ce qui change (adresses, niveaux de journalisation, options) vit **hors de l'image**.

| Objet | Pour | Exemple |
|---|---|---|
| **ConfigMap** | la configuration non sensible | `MEMO_ENV=formation` |
| **Secret** | les données sensibles | une clé d'API, un mot de passe |

On les injecte en **variables d'environnement** (`envFrom`, `valueFrom`) ou en **fichiers** montés dans le conteneur.

## Ce qu'un Secret protège… et ne protège pas

> ⚠️ Un Secret est seulement **encodé en base64**, pas chiffré : `echo … | base64 -d` le relit. Il est protégé par les **droits d'accès** (RBAC, chapitre 7) et, si on l'active, par le chiffrement d'etcd au repos.

Les bonnes pratiques :

- ne **jamais** commiter un manifeste Secret contenant la valeur : on le crée avec `kubectl create secret`, ou on utilise un outil dédié (Sealed Secrets, External Secrets Operator avec un coffre comme Vault) ;
- limiter qui peut lire les Secrets d'un namespace ;
- préférer les fichiers montés aux variables d'environnement pour les secrets (les variables fuient plus facilement dans les journaux).

## Le piège des « service links »

Par défaut, Kubernetes injecte dans chaque pod des variables pour **chaque Service** du namespace : pour un Service nommé `memo`, il ajoute `MEMO_PORT=tcp://10.96.51.41:80`, `MEMO_SERVICE_HOST`… Or Mémo lit justement `MEMO_PORT` pour choisir son port : sans précaution, le pod plante (`ValueError: invalid literal for int()`, puis `CrashLoopBackOff`).

C'est pourquoi le Deployment du chapitre 2 contient `enableServiceLinks: false` : ces variables héritées des débuts de Kubernetes sont inutiles (le DNS du cluster les remplace) et peuvent écraser ta configuration. Retiens le réflexe : une variable qui a une valeur inattendue ? `kubectl exec deploy/memo -- env`.

## Modifier une configuration

Une variable d'environnement est lue **au démarrage** : après un changement de ConfigMap, il faut redémarrer les pods (`kubectl rollout restart deployment/memo`).
