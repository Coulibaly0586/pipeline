---
title: Installer Traefik et publier Mémo avec une HTTPRoute
points: 55
checks:
  - name: "La Gateway API est installée (CRD)"
    run: |-
      kubectl get crd httproutes.gateway.networking.k8s.io -o jsonpath='{.metadata.name}'
    expect:
      equals: "httproutes.gateway.networking.k8s.io"
  - name: "La route de Mémo est acceptée par la Gateway"
    run: |-
      kubectl -n memo get httproute memo -o jsonpath='{.status.parents[0].conditions[?(@.type=="Accepted")].status}'
    expect:
      equals: "True"
  - name: "Mémo répond sur http://memo.localhost:8088"
    run: |-
      curl -s -H 'Host: memo.localhost' http://127.0.0.1:8088/sante
    expect:
      contains: '"statut": "ok"'
hints:
  - "Route non acceptée : kubectl -n memo describe httproute memo affiche la raison (Gateway introuvable, namespace refusé…)."
  - "curl -H 'Host: memo.localhost' simule le nom d'hôte ; dans un navigateur, *.localhost pointe déjà vers ta machine."
---

**1. Les CRD de la Gateway API** (version standard, épinglée) :

```bash
kubectl apply --server-side -f https://github.com/kubernetes-sigs/gateway-api/releases/download/v1.7.0/standard-install.yaml
kubectl get crd | grep gateway.networking
```

**2. Traefik avec Helm.** Ses valeurs, dans `~/memo-k8s/traefik-values.yaml` :

```yaml
providers:
  kubernetesGateway:
    enabled: true              # Traefik implémente la Gateway API
gateway:
  listeners:
    web:
      port: 8000
      protocol: HTTP
      namespacePolicy:
        from: All              # les HTTPRoute de tous les namespaces peuvent s'y rattacher
service:
  spec:
    type: NodePort           # pas de répartiteur de charge cloud dans kind
ports:
  web:
    nodePort: 30080            # relié au port 8088 de la VM (chapitre 1)
```

```bash
cd ~/memo-k8s
nano traefik-values.yaml
helm repo add traefik https://traefik.github.io/charts
helm repo update
helm install traefik traefik/traefik --version 43.1.0 --namespace traefik --create-namespace -f traefik-values.yaml --wait
kubectl get gatewayclass,gateway -A
```

**3. La route de Mémo** : `~/memo-k8s/manifests/httproute.yaml`

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: memo
  namespace: memo
spec:
  parentRefs:
    - name: traefik-gateway
      namespace: traefik
  hostnames:
    - memo.localhost
  rules:
    - backendRefs:
        - name: memo
          port: 80
```

```bash
nano manifests/httproute.yaml
kubectl apply -f manifests/httproute.yaml
kubectl -n memo get httproute memo
curl -s -H 'Host: memo.localhost' http://127.0.0.1:8088/sante; echo
```
