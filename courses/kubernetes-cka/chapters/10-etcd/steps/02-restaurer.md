---
title: Restaurer après un accident
points: 40
checks:
  - name: "etcd tourne sur le dossier restauré"
    run: |-
      kubectl -n kube-system get pod etcd-memo-control-plane -o jsonpath='{.spec.containers[0].command}' | grep -o -- '--data-dir=[^"]*'
    expect:
      equals: "--data-dir=/var/lib/etcd/restaure"
  - name: "Le cluster est revenu à l'instantané : temoin-avant est revenu, temoin-apres a disparu"
    run: |-
      kubectl -n memo get configmap temoin-avant temoin-apres --ignore-not-found -o name
    expect:
      equals: "configmap/temoin-avant"
  - name: "Mémo répond toujours par la Gateway"
    run: |-
      curl -s -H 'Host: memo.localhost' http://127.0.0.1:8088/sante
    expect:
      contains: '"statut": "ok"'
hints:
  - "Pendant le redémarrage d'etcd, kubectl répond « connection refused » : c'est normal, patiente une à deux minutes."
  - "Le dossier restauré doit être sous /var/lib/etcd : c'est le seul dossier du nœud monté dans le pod etcd."
  - "Après la restauration, un nœud qui tombe n'est plus signalé ? Le controller-manager garde l'ancien état en mémoire : redémarre-le (dernier bloc)."
---

Un accident : le témoin est supprimé, et un objet est créé après la sauvegarde.

```bash
kubectl -n memo delete configmap temoin-avant
kubectl -n memo create configmap temoin-apres --from-literal=moment="après la sauvegarde"
kubectl -n memo get configmaps
```

Restaure l'instantané dans un **nouveau** dossier de données (sous `/var/lib/etcd`, monté depuis le nœud) :

```bash
kubectl -n kube-system exec etcd-memo-control-plane -- etcdutl snapshot restore /var/lib/etcd/sauvegarde.db --data-dir /var/lib/etcd/restaure
```

Fais pointer etcd vers ce dossier, dans son manifeste statique, sur le nœud du plan de contrôle :

```bash
docker exec memo-control-plane sed -i 's#--data-dir=/var/lib/etcd$#--data-dir=/var/lib/etcd/restaure#' /etc/kubernetes/manifests/etcd.yaml
docker exec memo-control-plane grep -- --data-dir /etc/kubernetes/manifests/etcd.yaml
```

Le kubelet redémarre etcd ; le serveur d'API perd sa base quelques instants, puis se reconnecte :

```bash
until kubectl -n memo get configmap temoin-avant 2> /dev/null; do sleep 5; done
kubectl -n memo get configmaps            # temoin-avant est revenu, temoin-apres a disparu
kubectl get nodes
```

Dernier geste, recommandé par la documentation de Kubernetes : redémarrer les composants qui gardent **en mémoire** l'état d'avant la restauration (le scheduler, le controller-manager et les kubelets). Sans ça, ils peuvent ignorer des changements, comme un nœud qui tombe ou un pod à recréer.

```bash
docker exec memo-control-plane sh -c 'crictl stop $(crictl ps -q --name "kube-controller-manager|kube-scheduler")'
for noeud in memo-control-plane memo-worker memo-worker2; do docker exec $noeud systemctl restart kubelet; done
kubectl -n kube-system wait --for=condition=Ready pod -l tier=control-plane --timeout=3m
kubectl wait --for=condition=Ready nodes --all --timeout=3m
```

> 💡 Sur un vrai cluster, on copie le fichier de sauvegarde sur le nœud (il ne s'y trouve plus forcément), et on arrête le serveur d'API pendant la restauration, en déplaçant son manifeste hors de `/etc/kubernetes/manifests`.
