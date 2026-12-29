---
title: Argo CD déploie Mémo
points: 60
checks:
  - name: "L'Application memo est synchronisée et en bonne santé"
    run: |-
      kubectl --context kind-noteo -n argocd get application memo -o jsonpath='{.status.sync.status} {.status.health.status}'
    expect:
      equals: "Synced Healthy"
  - name: "Elle lit le serveur Git interne, et déploie dans noteo"
    run: |-
      kubectl --context kind-noteo -n argocd get application memo -o jsonpath='{.spec.source.repoURL} {.spec.source.path} {.spec.destination.namespace}'
    expect:
      equals: "ssh://git@noteo-git/srv/git/noteo.git charts/memo noteo"
  - name: "Synchronisation automatique, avec prune et selfHeal"
    run: |-
      kubectl --context kind-noteo -n argocd get application memo -o jsonpath='{.spec.syncPolicy.automated.prune} {.spec.syncPolicy.automated.selfHeal}'
    expect:
      equals: "true true"
  - name: "Plus d'installation manuelle : aucune release Helm dans noteo"
    run: |-
      helm --kube-context kind-noteo list -n noteo -q | wc -l
    expect:
      equals: "0"
  - name: "La définition de l'Application est dans le dépôt (argocd/memo.yaml)"
    run: |-
      git -C depot ls-tree -r --name-only HEAD | grep -cx 'argocd/memo.yaml'
    expect:
      equals: "1"
  - name: "Mémo répond toujours sur le port 8095"
    run: |-
      curl -s http://127.0.0.1:8095/sante
    expect:
      contains: '"statut": "ok"'
hints:
  - "Depuis le cluster, le serveur Git s'appelle noteo-git (port 22) : ssh://git@noteo-git/srv/git/noteo.git"
  - "Argo CD a besoin de la clé pour lire le dépôt : un Secret dans argocd, avec le label argocd.argoproj.io/secret-type=repository."
  - "Les images d'Argo CD sont nombreuses : son installation peut prendre plusieurs minutes."
---

Dans l'ordre décrit dans la théorie :

1. **retire** l'installation de recette (`helm uninstall` dans `noteo`) ;
2. **installe Argo CD** dans le namespace `argocd`, en version **v3.6.6**, comme dans le cours GitOps ;
3. donne-lui **accès au dépôt** (un Secret de type `repository`, avec la clé `outils/cle`) ;
4. écris l'Application `memo` dans `depot/argocd/memo.yaml` : le chart `charts/memo` de la branche `main`, déployé dans `noteo` (namespace créé si besoin), synchronisation **automatique** avec `prune` et `selfHeal` ;
5. **commite et pousse** ce fichier, puis applique-le au cluster.

Pour suivre :

```bash
kubectl --context kind-noteo -n argocd get applications
kubectl --context kind-noteo -n noteo get pods
curl -s http://127.0.0.1:8095/sante
```

Teste `selfHeal`, comme en vrai : change quelque chose à la main, puis regarde Argo CD le remettre en place.

```bash
kubectl --context kind-noteo -n noteo set env deployment/memo MEMO_VERSION=9.9.9
sleep 20
curl -s http://127.0.0.1:8095/sante        # de nouveau 2.0.0 : Git a le dernier mot
```

(Pas de `kubectl scale --replicas=2` pour ce test : deux Mémo écriraient le même fichier de notes.)
