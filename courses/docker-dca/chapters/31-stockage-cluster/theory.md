## Le problème à l'échelle

- Un volume **local** n'existe **que sur une machine** (son `/var/lib/docker/volumes`).
- En **Swarm** ou **Kubernetes**, un conteneur peut être replanifié sur **n'importe quel nœud** (panne, mise à jour).
- S'il redémarre sur le nœud B, son volume est resté sur le nœud A : **base vide !**

> ⚠️ **Les données doivent suivre le conteneur**, quel que soit le nœud où il tourne.

## Les solutions

- **Stockage réseau** : NFS, Ceph, GlusterFS… Le volume vit sur le réseau et se monte depuis n'importe quel nœud.
- **Plugins Docker** pour des stockages externes (cloud, SAN) : `docker plugin install …`.
- Le driver **`local`** sait déjà monter du **NFS** :

```bash
docker volume create --driver local \
  --opt type=nfs --opt o=addr=192.168.1.20,rw --opt device=:/exports/nourri \
  nourri_nfs
```

- En **Kubernetes** : **PersistentVolume (PV)**, **PersistentVolumeClaim (PVC)** et **StorageClass**.

## Pour Nourri

- Aujourd'hui : des volumes **locaux** suffisent, il n'y a qu'un serveur.
- Demain, sur Kubernetes : un **StatefulSet** pour PostgreSQL, avec ses PV / PVC.
- La persistance distribuée est **le dernier verrou avant une vraie production multi-serveurs**.
