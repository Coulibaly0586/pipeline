---
title: Créer un cluster à trois nœuds
points: 50
checks:
  - name: "Le cluster a trois nœuds Ready"
    run: |-
      kubectl get nodes --no-headers | grep -cw Ready
    expect:
      equals: "3"
  - name: "kubectl pointe sur le cluster memo"
    run: |-
      kubectl config current-context
    expect:
      equals: "kind-memo"
  - name: "Le plan de contrôle tourne (apiserver, etcd, scheduler, controller-manager)"
    run: |-
      kubectl -n kube-system get pods -l tier=control-plane --no-headers | grep -c Running
    expect:
      equals: "4"
hints:
  - "Le port 8088 de la VM est relié au port 30080 du cluster : la Gateway du chapitre 3 y sera joignable."
  - "kind delete cluster --name memo puis kind create cluster … pour repartir de zéro."
---

Le cluster se **déclare** dans un fichier, `~/memo-k8s/kind.yaml` :

```yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
name: memo
nodes:
  - role: control-plane
    extraPortMappings:
      - containerPort: 30080   # le NodePort de la Gateway (chapitre 3)
        hostPort: 8088         # joignable sur http://<VM>:8088
        protocol: TCP
  - role: worker
  - role: worker
```

```bash
cd ~/memo-k8s
nano kind.yaml
kind create cluster --config kind.yaml
kubectl wait --for=condition=Ready nodes --all --timeout=180s   # les nœuds de travail arrivent un peu après
kubectl get nodes -o wide
kubectl -n kube-system get pods -o wide        # les composants du plan de contrôle sont des pods
docker ps --format '{{.Names}}'                 # chaque nœud est un conteneur
kubectl explain pod.spec.containers | head -20
```
