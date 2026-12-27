---
title: Les équipes
points: 35
checks:
  - name: "Au moins deux équipes sont déclarées dans Git"
    run: |-
      git fetch -q && git ls-tree --name-only origin/main equipes/ | grep -c '\.yaml$'
    expect:
      gt: 1
  - name: "Chaque équipe déclarée a son Application, synchronisée et en bonne santé"
    run: |-
      for f in $(git ls-tree --name-only origin/main equipes/ | grep '\.yaml$'); do n=$(git show "origin/main:$f" | awk '$1 == "nom:" {print $2}'); kubectl --context kind-gitops -n argocd get application "memo-$n" -o jsonpath='{.status.sync.status}/{.status.health.status}{"\n"}' 2>&1; done | sort -u
    expect:
      equals: "Synced/Healthy"
  - name: "Chaque équipe a le nombre de réplicas de son fichier"
    run: |-
      for f in $(git ls-tree --name-only origin/main equipes/ | grep '\.yaml$'); do c=$(git show "origin/main:$f"); n=$(awk '$1 == "nom:" {print $2}' <<< "$c"); r=$(awk '$1 == "replicas:" {print $2}' <<< "$c"); p=$(kubectl --context kind-gitops -n "memo-$n" get deployment "memo-$n" -o jsonpath='{.status.readyReplicas}' 2>&1); [ "$p" = "$r" ] || echo "$n : $p prêt(s) sur $r"; done; echo fin
    expect:
      equals: "fin"
  - name: "Chaque équipe répond sur le port de son fichier"
    run: |-
      for f in $(git ls-tree --name-only origin/main equipes/ | grep '\.yaml$'); do c=$(git show "origin/main:$f"); n=$(awk '$1 == "nom:" {print $2}' <<< "$c"); p=$(awk '$1 == "nodePort:" {print $2}' <<< "$c"); docker exec gitops-control-plane curl -s "localhost:$p/sante" | grep -q '"statut": "ok"' || echo "$n ne répond pas sur $p"; done; echo fin
    expect:
      equals: "fin"
hints:
  - "Le nom de la release Helm est celui de l'Application : le Deployment de l'équipe alpha s'appelle memo-alpha."
  - "helm.parameters (replicaCount, service.nodePort) dans le modèle : leurs valeurs viennent du fichier de l'équipe."
  - "CreateNamespace=true dans les syncOptions du modèle, comme au chapitre 5."
---

**Ce qui est attendu :**

- les fichiers **`equipes/alpha.yaml`** (1 réplica, port 30083) et **`equipes/beta.yaml`** (2 réplicas, port 30084), commités et poussés ;
- pour chaque équipe, une Application **`memo-<nom>`** générée, **synchronisée** et en **bonne santé** ;
- le bon **nombre de réplicas** et le bon **port**, réglés par le seul fichier de l'équipe.
