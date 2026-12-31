---
title: Isoler Mémo avec une NetworkPolicy
points: 40
checks:
  - name: "La NetworkPolicy n'autorise que le namespace traefik"
    run: |-
      kubectl -n memo get networkpolicy memo-isolement -o jsonpath='{.spec.ingress[0].from[0].namespaceSelector.matchLabels.kubernetes\.io/metadata\.name}'
    expect:
      equals: "traefik"
  - name: "Mémo répond toujours par la Gateway (Traefik est autorisé)"
    run: |-
      curl -s -H 'Host: memo.localhost' http://127.0.0.1:8088/sante
    expect:
      contains: '"statut": "ok"'
  - name: "Un pod d'un autre namespace ne le joint plus"
    run: |-
      kubectl -n default delete pod intrus --ignore-not-found > /dev/null 2>&1; kubectl -n default run intrus --restart=Never --image=busybox:1.37 -- sh -c 'wget -qO- -T 4 http://memo.memo.svc.cluster.local/sante > /dev/null 2>&1 && echo joignable || echo bloque' > /dev/null && kubectl -n default wait --for=jsonpath='{.status.phase}'=Succeeded pod/intrus --timeout=3m > /dev/null 2>&1; kubectl -n default logs intrus; kubectl -n default delete pod intrus --wait=false > /dev/null 2>&1
    expect:
      equals: "bloque"
hints:
  - "Le pod intrus attend 4 secondes avant d'abandonner : c'est la preuve que le trafic est bloqué."
---

`~/memo-k8s/manifests/networkpolicy.yaml` :

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: memo-isolement
  namespace: memo
spec:
  podSelector:
    matchLabels:
      app: memo
  policyTypes: [Ingress]
  ingress:
    - from:
        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: traefik
      ports:
        - port: 8080
```

```bash
cd ~/memo-k8s
kubectl run intrus -n default --rm -i --restart=Never --pod-running-timeout=3m --image=busybox:1.37 -- wget -qO- -T 4 http://memo.memo.svc.cluster.local/sante   # joignable, avant
nano manifests/networkpolicy.yaml
kubectl apply -f manifests/networkpolicy.yaml
kubectl run intrus -n default --rm -i --restart=Never --pod-running-timeout=3m --image=busybox:1.37 -- wget -qO- -T 4 http://memo.memo.svc.cluster.local/sante   # bloqué
curl -s -H 'Host: memo.localhost' http://127.0.0.1:8088/sante; echo                                       # par Traefik : toujours ok
```
