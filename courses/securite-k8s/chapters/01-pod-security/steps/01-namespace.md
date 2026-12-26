---
title: Un namespace en mode restricted
points: 35
checks:
  - name: "Le cluster secu est prêt, avec l'image de Mémo"
    run: |-
      echo "$(kubectl --context kind-secu get nodes --no-headers | grep -cw Ready) $(docker exec secu-control-plane crictl images | grep -c 'docker.io/library/memo *2.0.0')"
    expect:
      equals: "1 1"
  - name: "Le namespace memo impose le niveau restricted"
    run: |-
      kubectl --context kind-secu get namespace memo -o jsonpath='{.metadata.labels.pod-security\.kubernetes\.io/enforce}'
    expect:
      equals: "restricted"
  - name: "Un pod privilégié est refusé par l'API (dry-run, rien n'est créé)"
    run: |-
      kubectl --context kind-secu -n memo run essai --image=memo:2.0.0 --privileged --dry-run=server 2>&1
    expect:
      contains: "violates PodSecurity \"restricted"
hints:
  - "kind, kubectl et Helm s'installent comme au chapitre 1 du cours Kubernetes."
  - "Les labels pod-security.kubernetes.io/… se posent sur le namespace, pas sur les pods."
---

Un cluster d'un nœud, et l'image de Mémo (le projet du cours Observabilité) :

```bash
mkdir -p ~/memo-secu && cd ~/memo-secu
git clone --depth 1 --filter=blob:none --sparse https://github.com/Coulibaly0586/pipeline.git /tmp/pipeline
git -C /tmp/pipeline sparse-checkout set projets/obs-memo
cp -r /tmp/pipeline/projets/obs-memo app && rm -rf /tmp/pipeline
kind create cluster --name secu
docker build -t memo:2.0.0 app/
kind load docker-image memo:2.0.0 --name secu
```

Le namespace de Mémo, `namespace.yaml`, en mode **restricted** :

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: memo
  labels:
    pod-security.kubernetes.io/enforce: restricted
    pod-security.kubernetes.io/enforce-version: latest
    pod-security.kubernetes.io/warn: restricted
    pod-security.kubernetes.io/audit: restricted
```

```bash
kubectl apply -f namespace.yaml
```

Essaie un pod dangereux, en **dry-run côté serveur** (l'API le valide, sans rien créer) :

```bash
kubectl -n memo run essai --image=memo:2.0.0 --privileged --dry-run=server
kubectl -n memo run essai --image=memo:2.0.0 --dry-run=server     # même sans --privileged : refusé
```

Lis le message : il liste chaque règle de *restricted* que le pod enfreint.
