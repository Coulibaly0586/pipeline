---
title: Une installation de recette
points: 40
checks:
  - name: "Mémo est prêt dans le namespace noteo"
    run: |-
      kubectl --context kind-noteo -n noteo get deployment memo -o jsonpath='{.status.readyReplicas}'
    expect:
      equals: "1"
  - name: "Son volume est lié (Bound)"
    run: |-
      kubectl --context kind-noteo -n noteo get pvc -o jsonpath='{.items[*].status.phase}'
    expect:
      equals: "Bound"
  - name: "Il répond sur http://127.0.0.1:8095"
    run: |-
      curl -s http://127.0.0.1:8095/sante
    expect:
      contains: '"statut": "ok"'
  - name: "Il peut écrire ses notes (le volume est inscriptible)"
    run: |-
      kubectl --context kind-noteo -n noteo exec deploy/memo -- sh -c 'touch /app/data/.essai && rm /app/data/.essai && echo inscriptible'
    expect:
      equals: "inscriptible"
hints:
  - "Un pod Pending : kubectl describe pod le dit (volume non lié, image introuvable, ressources)."
  - "Un pod qui redémarre en boucle : kubectl logs --previous montre l'erreur, souvent « Permission denied » sur /app/data (fsGroup)."
  - "« invalid literal for int() … tcp:// » ? Kubernetes injecte une variable MEMO_PORT=tcp://… pour le Service memo (les service links), et Mémo la lit comme son port : enableServiceLinks: false dans le pod."
---

Installe le chart une fois, à la main, dans le namespace `noteo`, comme en recette :

```bash
cd ~/noteo
helm install memo depot/charts/memo -n noteo --create-namespace --kube-context kind-noteo --wait --timeout 3m
kubectl --context kind-noteo -n noteo get pods,pvc,svc
# Le NodePort met quelques secondes à répondre après le démarrage
until curl -sf http://127.0.0.1:8095/sante; do sleep 2; done
```

Si le pod ne démarre pas, c'est le moment de corriger le chart : lis `kubectl describe` et `kubectl logs`, corrige, puis `helm upgrade` avec les mêmes options.

N'ajoute **aucune note** ici : les notes des clients arriveront à la bascule.
