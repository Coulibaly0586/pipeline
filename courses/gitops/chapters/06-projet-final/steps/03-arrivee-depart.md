---
title: Une arrivée, un départ
points: 35
checks:
  - name: "L'équipe gamma est arrivée par un commit"
    run: |-
      git log origin/main --diff-filter=A --format=%h -- equipes/gamma.yaml | grep -c .
    expect:
      gt: 0
  - name: "Son Application est synchronisée et en bonne santé"
    run: |-
      kubectl --context kind-gitops -n argocd get application memo-gamma -o jsonpath='{.status.sync.status}/{.status.health.status}'
    expect:
      equals: "Synced/Healthy"
  - name: "L'équipe beta est partie par un commit"
    run: |-
      git log origin/main --diff-filter=D --format=%h -- equipes/beta.yaml | grep -c .
    expect:
      gt: 0
  - name: "Son Application et ses ressources ont disparu"
    run: |-
      echo "$(kubectl --context kind-gitops -n argocd get application memo-beta --ignore-not-found -o name | wc -l) $(kubectl --context kind-gitops -n memo-beta get deployment,service --ignore-not-found -o name 2> /dev/null | wc -l)"
    expect:
      equals: "0 0"
hints:
  - "Rien à faire dans le cluster : un fichier ajouté, un fichier retiré, deux commits poussés."
  - "Si le Deployment de beta reste, le finalizer manque au modèle (étape 1)."
  - "Le namespace memo-beta peut rester : Argo CD ne supprime pas un namespace qu'il a seulement créé."
---

**Ce qui est attendu**, uniquement par Git :

- l'arrivée de l'équipe **`gamma`** (1 réplica, port 30085) : un fichier, un commit ; son Application apparaît, se synchronise et devient saine ;
- le départ de l'équipe **`beta`** : son fichier retiré, un commit ; son Application **et** ses ressources (Deployment, Service) disparaissent.

✔️ **Projet terminé.** Une plateforme où une équipe arrive ou part par un commit, sans un seul `kubectl` : c'est GitOps à l'échelle. Prochaine étape : le [cours Sécurité de Kubernetes](/cours/securite-k8s).
