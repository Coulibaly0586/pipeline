## La démarche

On a réutilisé l'outillage de l'équipe (le serveur Git interne), passé la main **dans l'ordre** (pousser, retirer la recette, déployer par Argo CD), et versionné jusqu'à la définition de l'Application.

## L'Application

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: memo
  namespace: argocd
spec:
  project: default
  source:
    repoURL: ssh://git@noteo-git/srv/git/noteo.git
    targetRevision: main
    path: charts/memo
  destination:
    server: https://kubernetes.default.svc
    namespace: noteo
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
      - CreateNamespace=true
```

```bash
helm uninstall memo -n noteo --kube-context kind-noteo
kubectl --context kind-noteo create namespace argocd
kubectl --context kind-noteo apply -n argocd --server-side --force-conflicts \
  -f https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.6/manifests/install.yaml
kubectl --context kind-noteo -n argocd create secret generic depot-noteo \
  --from-literal=type=git --from-literal=url=ssh://git@noteo-git/srv/git/noteo.git \
  --from-literal=insecure=true --from-file=sshPrivateKey=outils/cle
kubectl --context kind-noteo -n argocd label secret depot-noteo argocd.argoproj.io/secret-type=repository
git -C depot add argocd/memo.yaml && git -C depot commit -m "Argo CD : l'Application memo" && git -C depot push
kubectl --context kind-noteo apply -f depot/argocd/memo.yaml
```

## Les erreurs fréquentes

- **`127.0.0.1:2223` dans l'Application** : c'est l'adresse vue de ta machine. Depuis le cluster, le serveur s'appelle `noteo-git`, sur le port 22.
- **Garder la release Helm** : Helm et Argo CD gèrent alors les mêmes objets, et le moindre `helm upgrade` défait ce qu'Argo CD a appliqué.
- **Commiter la clé privée** avec le dépôt : elle reste dans `outils/`, hors de Git.
- **Une Application jamais commitée** : le jour où le cluster est recréé, personne ne sait comment Mémo était déployé.
