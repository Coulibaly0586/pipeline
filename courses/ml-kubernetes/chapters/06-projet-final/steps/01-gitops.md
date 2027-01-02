---
title: Git prend la main
points: 35
checks:
  - name: "Le dépôt distant contient les manifestes, et pas la clé privée"
    run: |-
      git fetch -q origin 2> /dev/null; echo "$(git ls-tree -r --name-only origin/main | grep -cE '^k8s/(api|hpa|mlflow|pdb|prometheus|reentrainement|rollout|trafic)\.yaml$') $(git ls-tree -r --name-only origin/main | grep -c 'depot-git/cle$')"
    expect:
      equals: "8 0"
  - name: "L'Application kori suit le dossier k8s de la branche main, et corrige seule les écarts"
    run: |-
      kubectl --context kind-kori -n argocd get application kori -o jsonpath='{.spec.source.path} {.spec.source.targetRevision} {.spec.syncPolicy.automated.prune} {.spec.syncPolicy.automated.selfHeal}'
    expect:
      equals: "k8s main true true"
  - name: "Elle est synchronisée avec le dernier commit, et rien n'est en échec"
    run: |-
      r=$(git ls-remote origin main | cut -c1-40); kubectl --context kind-kori -n argocd get application kori -o jsonpath='{.status.sync.status} {.status.health.status} {.status.sync.revision}' | sed "s/$r/dernier commit/; s/ Progressing / Healthy /"
    expect:
      equals: "Synced Healthy dernier commit"
hints:
  - "« ComparisonError … default AppProject » : Argo CD core n'a pas créé le projet default. La consigne donne la commande."
  - "L'Application ne voit pas ton commit : Argo CD relit le dépôt toutes les 3 minutes. Force-le avec l'annotation argocd.argoproj.io/refresh=normal."
  - "Toujours OutOfSync : kubectl -n argocd get application kori -o jsonpath='{.status.resources}' dit quelle ressource diffère."
---

Le serveur Git, un conteneur sur le réseau de kind. Une paire de clés, puis `depot-git/Dockerfile` :

```bash
cd ~/kori-k8s && mkdir -p depot-git argocd
ssh-keygen -t ed25519 -f depot-git/cle -N "" -C "kori"
```

```dockerfile
# Un serveur Git en SSH, comme GitHub en miniature : seul git est permis (git-shell)
FROM alpine:3.22
RUN apk add --no-cache openssh git \
 && adduser -D -s /usr/bin/git-shell git \
 && echo "git:*" | chpasswd -e \
 && ssh-keygen -A \
 && install -d -o git -g git -m 700 /home/git/.ssh \
 && git init --bare -b main /srv/git/kori.git \
 && chown -R git:git /srv/git
COPY --chown=git:git --chmod=600 cle.pub /home/git/.ssh/authorized_keys
EXPOSE 22
CMD ["/usr/sbin/sshd", "-D", "-e"]
```

```bash
cd ~/kori-k8s
docker build -t kori-depot depot-git
docker run -d --name kori-depot --network kind -p 127.0.0.1:2223:22 --restart unless-stopped kori-depot
echo 'depot-git/cle' > .gitignore
git init -b main
git config core.sshCommand "ssh -i $PWD/depot-git/cle -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null"
git remote add origin ssh://git@127.0.0.1:2223/srv/git/kori.git
```

Argo CD, en version core, avec son projet par défaut et l'accès au dépôt :

```bash
cd ~/kori-k8s
kubectl create namespace argocd
kubectl apply -n argocd --server-side --force-conflicts \
  -f https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.6/manifests/core-install.yaml
kubectl -n argocd wait --for=condition=Available deployment --all --timeout=10m
kubectl apply -f - <<'EOF'
apiVersion: argoproj.io/v1alpha1
kind: AppProject
metadata: { name: default, namespace: argocd }
spec:
  sourceRepos: ["*"]
  destinations: [{ server: "*", namespace: "*" }]
  clusterResourceWhitelist: [{ group: "*", kind: "*" }]
EOF
kubectl -n argocd create secret generic depot-kori \
  --from-literal=type=git --from-literal=insecure=true \
  --from-literal=url=ssh://git@kori-depot/srv/git/kori.git \
  --from-file=sshPrivateKey=depot-git/cle
kubectl -n argocd label secret depot-kori argocd.argoproj.io/secret-type=repository
```

**À toi** :

1. écris `argocd/kori.yaml`, l'Application `kori` : le dossier `k8s` de la branche `main`, vers le namespace `kori` de ce cluster, synchronisée automatiquement, avec suppression de ce qui disparaît de Git et correction des écarts ;
2. commite tout, pousse, puis applique `argocd/kori.yaml`. C'est ton **dernier** `kubectl apply`.
