---
title: "Mon application plante au démarrage dans Kubernetes, pas dans Docker"
date: 2026-12-29
type: erreur
resume: "La même image démarre sous Docker et plante en boucle dans Kubernetes. Le Service porte le nom de l'application, et Kubernetes injecte une variable qui écrase sa configuration."
cours: kubernetes-cka
chapitre: 03-services-gateway
tags: [kubernetes, service, variables, crashloopbackoff]
auteur: Seydou Coulibaly
symptome: "ValueError: invalid literal for int() with base 10: 'tcp://10.96.9.11:8080'"
---

## Le symptôme

L'image de Mémo tourne parfaitement avec `docker run`. Déployée dans Kubernetes avec un Service nommé `memo`, le pod redémarre en boucle (`CrashLoopBackOff`) et la sonde de disponibilité échoue (`connection refused`). Le journal du conteneur précédent dit :

```bash
kubectl logs deploy/memo --previous
```

```
ValueError: invalid literal for int() with base 10: 'tcp://10.96.9.11:8080'
```

## La cause

Pour chaque Service, Kubernetes injecte des **variables d'environnement** dans tous les pods du namespace : c'est un héritage de ses débuts, avant le DNS interne. Pour un Service `memo`, on obtient entre autres :

```
MEMO_SERVICE_HOST=10.96.9.11
MEMO_PORT=tcp://10.96.9.11:8080
```

Or Mémo lit justement `MEMO_PORT` pour savoir sur quel port écouter. Il reçoit `tcp://10.96.9.11:8080` au lieu de `8080`, et plante. Sous Docker, aucune variable de ce genre n'existe : l'image démarre.

Le piège touche toute application dont les variables commencent par le nom de son Service en majuscules (`REDIS_PORT`, `POSTGRES_PORT`, `API_HOST`…).

## La solution

Couper cette injection, inutile depuis que le DNS du cluster résout les noms des Services :

```yaml
spec:
  template:
    spec:
      enableServiceLinks: false
      containers:
        - name: memo
          image: memo:2.0.0
```

```bash
kubectl apply -f deployment.yaml
kubectl exec deploy/memo -- env | grep MEMO_    # il ne reste que les variables que tu as définies
```

## Pour éviter que ça revienne

- Mets `enableServiceLinks: false` par défaut dans tes manifestes et tes charts Helm : personne n'utilise plus ces variables.
- Préfixe tes variables d'application de façon distincte du nom du Service (`MEMO_APP_PORT`), ou nomme le Service autrement que l'application.
- Devant un `CrashLoopBackOff`, le premier réflexe est `kubectl logs --previous` : c'est le journal du conteneur qui vient de mourir, celui qui dit pourquoi.
