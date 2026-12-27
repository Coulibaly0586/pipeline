Une solution possible : celle du banc d'essai, appliquée et vérifiée automatiquement à chaque modification du cours. La tienne peut être différente et tout aussi juste : ce sont les vérifications qui comptent.

## Les choix importants

- Le générateur Git « files » lit `equipes/*.yaml` ; `goTemplate` donne accès à `.nom`, `.replicas`, `.nodePort`.
- Le finalizer de ressources supprime le Deployment et le Service d'une équipe retirée.
- `requeueAfterSeconds: 30` : Argo CD relit le dépôt toutes les 30 secondes au lieu de 3 minutes.

## Les fichiers

`argocd/memo-equipes.yaml` :

```yaml
# Solution de référence du projet final GitOps (le cours n'en donne pas : le banc en a une)
apiVersion: argoproj.io/v1alpha1
kind: ApplicationSet
metadata:
  name: memo-equipes
  namespace: argocd
spec:
  goTemplate: true
  goTemplateOptions: ["missingkey=error"]
  generators:
    - git:
        repoURL: ssh://git@depot-git/srv/git/memo.git
        revision: main
        files:
          - path: "equipes/*.yaml"
        requeueAfterSeconds: 30
  template:
    metadata:
      name: "memo-{{ .nom }}"
      finalizers:
        - resources-finalizer.argocd.argoproj.io
    spec:
      project: default
      source:
        repoURL: ssh://git@depot-git/srv/git/memo.git
        targetRevision: main
        path: charts/memo
        helm:
          parameters:
            - name: replicaCount
              value: "{{ .replicas }}"
            - name: service.nodePort
              value: "{{ .nodePort }}"
      destination:
        server: https://kubernetes.default.svc
        namespace: "memo-{{ .nom }}"
      syncPolicy:
        automated:
          prune: true
          selfHeal: true
        syncOptions:
          - CreateNamespace=true
```

`equipes/alpha.yaml` :

```yaml
nom: alpha
replicas: 1
nodePort: 30083
```

`equipes/gamma.yaml` :

```yaml
nom: gamma
replicas: 1
nodePort: 30085
```
