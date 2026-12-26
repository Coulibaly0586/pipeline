---
title: Prendre un instantané d'etcd
points: 40
checks:
  - name: "Le ConfigMap temoin-avant existait au moment de la sauvegarde"
    run: |-
      kubectl -n memo get configmap temoin-avant -o jsonpath='{.data.moment}'
    expect:
      equals: "avant la sauvegarde"
  - name: "L'instantané est valide (etcdutl snapshot status)"
    run: |-
      kubectl -n kube-system exec etcd-memo-control-plane -- etcdutl snapshot status /var/lib/etcd/sauvegarde.db -w json
    expect:
      matches: "\"revision\":[1-9]"
  - name: "Une copie est gardée hors du nœud, dans sauvegardes/etcd.db"
    run: |-
      stat -c %s sauvegardes/etcd.db
    expect:
      gt: 100000
hints:
  - "Les chemins des certificats sont dans le manifeste : kubectl -n kube-system get pod etcd-memo-control-plane -o yaml | grep pki"
  - "L'image d'etcd n'a pas de shell : on appelle etcdctl directement après kubectl exec … --."
---

Un témoin, créé **avant** la sauvegarde :

```bash
cd ~/memo-k8s
kubectl -n memo create configmap temoin-avant --from-literal=moment="avant la sauvegarde"
```

etcd est un pod du plan de contrôle. Regarde comment il est lancé :

```bash
kubectl -n kube-system get pods -l component=etcd -o wide
kubectl -n kube-system get pod etcd-memo-control-plane -o yaml | grep -E -- "--(data-dir|cert-file|key-file|trusted-ca-file|listen-client-urls)"
```

L'instantané, pris de l'intérieur du pod etcd avec les certificats du cluster :

```bash
kubectl -n kube-system exec etcd-memo-control-plane -- etcdctl \
  --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/etcd/server.crt \
  --key=/etc/kubernetes/pki/etcd/server.key \
  snapshot save /var/lib/etcd/sauvegarde.db
kubectl -n kube-system exec etcd-memo-control-plane -- etcdutl snapshot status /var/lib/etcd/sauvegarde.db -w table
```

`/var/lib/etcd` est un dossier du nœud : copie l'instantané hors du nœud (ici, sur ta machine) :

```bash
mkdir -p sauvegardes
docker cp memo-control-plane:/var/lib/etcd/sauvegarde.db sauvegardes/etcd.db
ls -lh sauvegardes/
```
