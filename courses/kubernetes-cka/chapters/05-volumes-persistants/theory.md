## Les données survivent-elles au pod ?

Le système de fichiers d'un conteneur disparaît avec lui. Pour des données durables, Kubernetes sépare la **demande** de stockage de sa **fourniture** :

| Objet | Rôle |
|---|---|
| **PersistentVolumeClaim** (PVC) | « j'ai besoin de 1 Gi en lecture-écriture » : écrit par l'équipe applicative |
| **PersistentVolume** (PV) | un vrai morceau de stockage (disque cloud, NFS, dossier local) |
| **StorageClass** | « comment créer un PV à la demande » : le **provisionnement dynamique** |

kind fournit la StorageClass `standard` (provisionneur *local-path*) : un PV est créé automatiquement pour chaque PVC.

## Les modes d'accès

| Mode | Sens |
|---|---|
| `ReadWriteOnce` (RWO) | monté en écriture par **un seul nœud** (la plupart des disques) |
| `ReadOnlyMany` (ROX) | lecture par plusieurs nœuds |
| `ReadWriteMany` (RWX) | écriture par plusieurs nœuds (NFS, CephFS…) |

> ⚠️ Avec un volume RWO, deux réplicas sur deux nœuds ne peuvent pas monter le même disque. Mémo passe donc à **1 réplica**, avec la stratégie **`Recreate`** : l'ancien pod libère le volume avant que le nouveau démarre. Pour une base de données répliquée, on utilise un **StatefulSet** (un volume par réplica).
