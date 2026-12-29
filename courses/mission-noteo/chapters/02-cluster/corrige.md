## La démarche

La cible est construite en petit, mais avec la même forme que la production : un plan de contrôle et un nœud de travail, un port d'accès fixe, une image à la version exacte de ce qui tourne aujourd'hui.

## La configuration de kind

```yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
name: noteo
nodes:
  - role: control-plane
    extraPortMappings:
      - containerPort: 30095   # le NodePort de Mémo
        hostPort: 8095
  - role: worker
```

```bash
kind create cluster --config kind.yaml --wait 120s
kubectl --context kind-noteo wait --for=condition=Ready nodes --all --timeout=3m
docker build -t memo:2.0.0 ancien/app
kind load docker-image memo:2.0.0 --name noteo
```

## Pourquoi un nœud de travail ?

Le nœud de contrôle porte une **teinte** (*taint*) : les applications n'y sont pas placées. Avec un seul nœud, kind retire cette teinte, et on prend de mauvaises habitudes : en production, un pod qui ne trouve pas de nœud de travail reste `Pending`.

## Les erreurs fréquentes

- **`memo:latest`** : Kubernetes cherche alors l'image sur Internet (`imagePullPolicy: Always` par défaut pour `latest`) et le pod finit en `ErrImagePull`.
- **Oublier `kind load`** après une reconstruction de l'image : le cluster garde l'ancienne.
- **Le port sur le mauvais nœud** : les `extraPortMappings` se déclarent sur le nœud dont on publie le port (ici, le nœud de contrôle ; un NodePort répond sur tous les nœuds).
