---
title: Le générateur
points: 30
checks:
  - name: "L'ApplicationSet memo-equipes lit les fichiers equipes/*.yaml du dépôt"
    run: |-
      kubectl --context kind-gitops -n argocd get applicationset memo-equipes -o jsonpath='{.spec.generators[0].git.repoURL} {.spec.generators[0].git.files[0].path}'
    expect:
      matches: "^ssh://git@depot-git/srv/git/memo\\.git equipes/.*\\.yaml$"
  - name: "Il est versionné dans le dépôt, et poussé"
    run: |-
      git fetch -q && git ls-tree -r --name-only origin/main argocd/ | grep -c "memo-equipes.yaml"
    expect:
      equals: "1"
  - name: "Les Applications générées détruisent leurs ressources quand elles disparaissent (finalizer)"
    run: |-
      kubectl --context kind-gitops -n argocd get applicationset memo-equipes -o jsonpath='{.spec.template.metadata.finalizers}'
    expect:
      contains: "resources-finalizer.argocd.argoproj.io"
hints:
  - "Le générateur git a besoin de repoURL, revision et files: [{path: \"equipes/*.yaml\"}] ; le Secret du dépôt du chapitre 3 sert aussi pour lui."
  - "Avec goTemplate: true, les valeurs du fichier s'écrivent {{ .nom }}, {{ .replicas }}…"
  - "requeueAfterSeconds sur le générateur : Argo CD relit le dépôt plus souvent (3 minutes par défaut)."
---

**Ce qui est attendu :**

- un ApplicationSet **`memo-equipes`** (namespace `argocd`), dont le générateur **Git « files »** lit `equipes/*.yaml` dans le dépôt du cours ;
- un modèle d'Application qui déploie le chart `charts/memo` dans le namespace **`memo-<nom>`**, en synchronisation automatique, et dont les Applications portent le **finalizer** de ressources ;
- le fichier **`argocd/memo-equipes.yaml`**, commité et poussé.
