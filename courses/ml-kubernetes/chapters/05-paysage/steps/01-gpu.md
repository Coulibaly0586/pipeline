---
title: Demander un GPU
points: 40
checks:
  - name: "Le diagnostic est relevé : le pod attendait parce qu'aucun nœud n'a de GPU"
    run: |-
      grep -co "Insufficient nvidia.com/gpu" paysage/diagnostic.txt
    expect:
      gt: 0
  - name: "Le nœud annonce un GPU (simulé)"
    run: |-
      kubectl --context kind-kori get node kori-control-plane -o jsonpath='{.status.allocatable.nvidia\.com/gpu}'
    expect:
      equals: "1"
  - name: "Le pod a alors été placé, et s'est terminé"
    run: |-
      kubectl --context kind-kori -n kori get pod besoin-gpu -o jsonpath='{.status.phase} {.spec.containers[0].resources.limits.nvidia\.com/gpu}'
    expect:
      equals: "Succeeded 1"
hints:
  - "kubectl describe pod donne la raison de l'attente, tout en bas, dans Events."
  - "Dans un chemin JSON, la barre oblique de nvidia.com/gpu s'écrit ~1 : /status/capacity/nvidia.com~1gpu."
---

Pas de GPU sur ta machine ? Aucune importance : ce qu'on étudie ici, c'est la façon dont Kubernetes les **attribue**. `paysage/gpu.yaml` :

```yaml
apiVersion: v1
kind: Pod
metadata: { name: besoin-gpu, namespace: kori }
spec:
  restartPolicy: Never
  containers:
    - name: entrainement
      image: kori-outils:1.0.0
      command: [python, -c, "print('sur le noeud GPU')"]
      resources: { limits: { nvidia.com/gpu: 1 } }
```

```bash
cd ~/kori-k8s && mkdir -p paysage
kubectl apply -f paysage/gpu.yaml
sleep 5
kubectl -n kori get pod besoin-gpu
kubectl -n kori describe pod besoin-gpu | tee paysage/diagnostic.txt | tail -n 5
```

`Pending`, et la raison est écrite : `Insufficient nvidia.com/gpu`. C'est le message que tu verras le plus souvent sur un cluster partagé.

Joue maintenant le rôle du *device plugin*, et annonce un GPU sur le nœud (une astuce de la documentation officielle, pour tester) :

```bash
kubectl patch node kori-control-plane --subresource=status --type=json \
  -p '[{"op": "add", "path": "/status/capacity/nvidia.com~1gpu", "value": "1"}]'
kubectl -n kori wait --for=jsonpath='{.status.phase}'=Succeeded pod/besoin-gpu --timeout=2m
kubectl -n kori logs besoin-gpu
```

Le pod est parti aussitôt. L'ordonnanceur ne sait pas ce qu'est un GPU : il **compte**. Ton conteneur n'a bien sûr accès à aucune carte ; un vrai device plugin la lui aurait branchée.
