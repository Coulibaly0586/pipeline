---
title: "kind create cluster --wait ne garantit pas que tous les nœuds sont prêts"
date: 2026-12-29
type: conseil
resume: "L'option --wait de kind n'attend que le plan de contrôle. Dans un script ou une CI, le nœud de travail peut encore être NotReady : il faut l'attendre explicitement."
cours: kubernetes-cka
chapitre: 01-architecture-cluster
tags: [kubernetes, kind, ci, scripts]
auteur: Seydou Coulibaly
---

## Le constat

Dans un script ou une CI, on crée un cluster de deux nœuds et on enchaîne aussitôt :

```bash
kind create cluster --config kind.yaml --wait 120s
kubectl get nodes --no-headers | grep -c " Ready "      # 1, alors qu'on attendait 2
```

`--wait` rend la main quand le **plan de contrôle** est prêt. Le nœud de travail, lui, rejoint le cluster quelques secondes plus tard. Un déploiement lancé dans cet intervalle reste `Pending` (« 0/2 nodes are available »), et une vérification qui compte les nœuds échoue… une fois sur deux, selon la vitesse de la machine.

## Ce qu'il faut faire

Attendre **tous** les nœuds, explicitement, juste après la création :

```bash
kind create cluster --config kind.yaml --wait 120s
kubectl wait --for=condition=Ready nodes --all --timeout=3m
```

## La règle générale

Dans un script, ne présume jamais qu'une ressource est prête parce que la commande qui l'a créée a rendu la main. `kubectl wait` sait attendre presque tout :

```bash
kubectl wait --for=condition=Available deployment/memo --timeout=2m     # un déploiement
kubectl wait --for=condition=Ready pod -l app=memo --timeout=2m         # des pods
kubectl wait --for=jsonpath='{.status.phase}'=Bound pvc/donnees         # un volume
```

Et pour ce qu'il ne sait pas attendre (un service HTTP derrière un NodePort, par exemple), une boucle avec un délai maximum :

```bash
fin=$((SECONDS + 60))
until curl -sf -o /dev/null http://127.0.0.1:8095/sante; do
  (( SECONDS < fin )) || { echo "le service ne répond pas" >&2; exit 1; }
  sleep 2
done
```

Un test qui passe « une fois sur deux » a presque toujours une attente qui manque.
