## Le scheduler choisit un nœud

Un pod créé n'a pas encore de nœud (`spec.nodeName` vide) : le **kube-scheduler** en choisit un. Il écarte d'abord les nœuds impossibles (pas assez de CPU ou de mémoire pour les `requests`, label manquant, taint non toléré, nœud en maintenance), puis classe les autres (charge, répartition).

| Outil | Côté | Effet |
|---|---|---|
| **label** + `nodeSelector` | pod | « seulement sur les nœuds qui ont ce label » |
| affinité (`nodeAffinity`, `podAntiAffinity`) | pod | la même idée, avec des préférences et des règles entre pods |
| **taint** | nœud | « personne ici, sauf ceux qui le tolèrent » |
| **toleration** | pod | autorise (sans l'imposer) un nœud marqué d'un taint |

Un taint a un effet : `NoSchedule` (pas de nouveaux pods), `PreferNoSchedule` (à éviter), `NoExecute` (les pods présents sont aussi chassés).

> 💡 Le nœud du plan de contrôle porte le taint `node-role.kubernetes.io/control-plane:NoSchedule` : c'est pour ça que tes applications n'y vont jamais. Un agent de supervision qui doit tourner partout le tolère.

## La maintenance d'un nœud

Avant de mettre à jour ou de redémarrer un nœud :

```bash
kubectl cordon memo-worker2      # plus de nouveaux pods (SchedulingDisabled)
kubectl drain memo-worker2 --ignore-daemonsets --delete-emptydir-data   # chasse les pods présents
# … maintenance …
kubectl uncordon memo-worker2    # le nœud reprend du travail
```

`drain` passe par l'API d'**éviction**, qui respecte les **PodDisruptionBudgets** (« au moins 1 pod de Mémo disponible ») : une application à plusieurs réplicas reste servie pendant la maintenance.

⚠️ Un pod attaché à un **volume local** (comme celui de Mémo avec la StorageClass de kind) ne peut renaître que sur le nœud qui porte ses données : pendant le drain de ce nœud, il reste en `Pending`. En production, on préfère un stockage réseau, ou une application répliquée.
