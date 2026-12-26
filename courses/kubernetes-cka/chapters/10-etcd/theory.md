## etcd, la mémoire du cluster

Tout ce que tu crées avec `kubectl` (Deployments, Services, Secrets, ConfigMaps, rôles…) est stocké dans **etcd**, une base clé-valeur. Le serveur d'API est le seul à lui parler. Perdre etcd, c'est perdre la description du cluster : les conteneurs continuent un temps, mais plus rien ne sait ce qui doit tourner.

> ⚠️ Les **volumes** (les notes de Mémo) ne sont pas dans etcd : ils se sauvegardent à part (Velero, instantanés de disque, ou `pg_dump` pour une base).

## Sauvegarder : un instantané

Sur un cluster kubeadm (et kind), etcd est un **pod statique** du plan de contrôle : décrit par un fichier, `/etc/kubernetes/manifests/etcd.yaml`, que le kubelet du nœud fait tourner lui-même. Il n'accepte que des clients munis d'un certificat :

```bash
etcdctl --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/etcd/server.crt \
  --key=/etc/kubernetes/pki/etcd/server.key \
  snapshot save /var/lib/etcd/sauvegarde.db
```

Un instantané est un fichier unique, à copier **hors du nœud** (et régulièrement : chaque nuit, par exemple).

## Restaurer

1. `etcdutl snapshot restore sauvegarde.db --data-dir <nouveau dossier>` crée un dossier de données neuf à partir de l'instantané ;
2. on fait pointer etcd vers ce dossier, dans son manifeste statique ;
3. le kubelet voit le manifeste modifié et redémarre etcd ; le serveur d'API se reconnecte ;
4. on redémarre les composants qui gardaient l'ancien état en mémoire : scheduler, controller-manager, kubelets.

Le cluster revient **exactement** à l'état de l'instantané : ce qui a été supprimé depuis revient, ce qui a été créé depuis disparaît.

| Outil | Rôle |
|---|---|
| `etcdctl` | client réseau : `snapshot save`, lecture des membres |
| `etcdutl` | outil hors ligne, sur les fichiers : `snapshot status`, `snapshot restore` |
