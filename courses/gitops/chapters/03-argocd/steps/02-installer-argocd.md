---
title: Installer Argo CD et lui ouvrir le dépôt
points: 25
checks:
  - name: "Argo CD 3.6.6 tourne : tous ses déploiements sont prêts"
    run: |-
      kubectl --context kind-gitops -n argocd get deployment argocd-server -o jsonpath='{.spec.template.spec.containers[0].image}{" "}{.status.readyReplicas}'
    expect:
      matches: "argocd:v3\\.6\\.6 1$"
  - name: "Le dépôt est déclaré pour Argo CD (Secret de type repository)"
    run: |-
      kubectl --context kind-gitops -n argocd get secrets -l argocd.argoproj.io/secret-type=repository -o jsonpath='{range .items[*]}{.data.url}{"\n"}{end}' | base64 -d 2> /dev/null
    expect:
      contains: "ssh://git@depot-git/srv/git/memo.git"
hints:
  - "--server-side évite l'erreur « annotation too long » sur les très grosses définitions de ressources d'Argo CD."
  - "kubectl -n argocd get pods : attends que tout soit Running."
---

Installe Argo CD, en version fixe, dans son namespace :

```bash
kubectl create namespace argocd
kubectl apply -n argocd --server-side --force-conflicts \
  -f https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.6/manifests/install.yaml
kubectl -n argocd wait --for=condition=Available deployment --all --timeout=10m
kubectl -n argocd get pods
```

Donne-lui accès au dépôt, avec la clé SSH, dans un Secret marqué comme dépôt :

```bash
kubectl -n argocd create secret generic depot-memo \
  --from-literal=type=git \
  --from-literal=url=ssh://git@depot-git/srv/git/memo.git \
  --from-literal=insecure=true \
  --from-file=sshPrivateKey=depot-git/cle
kubectl -n argocd label secret depot-memo argocd.argoproj.io/secret-type=repository
```

L'interface web, pour suivre la suite (identifiant `admin`) :

```bash
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath='{.data.password}' | base64 -d; echo
kubectl -n argocd port-forward svc/argocd-server 8443:443 > /dev/null &
# https://127.0.0.1:8443 (certificat autosigné : accepte l'avertissement)
```
