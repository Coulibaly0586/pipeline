---
title: Une mise à jour ratée, puis le retour arrière
points: 40
checks:
  - name: "La panne a été observée : rapports/panne.txt contient ErrImagePull ou ImagePullBackOff"
    run: |-
      grep -cE "ErrImagePull|ImagePullBackOff" rapports/panne.txt
    expect:
      gt: 0
  - name: "Le retour arrière a remis memo:1.1.0"
    run: |-
      kubectl -n memo get deployment memo -o jsonpath='{.spec.template.spec.containers[0].image}'
    expect:
      equals: "memo:1.1.0"
  - name: "Mémo répond de nouveau"
    run: |-
      curl -s -H 'Host: memo.localhost' http://127.0.0.1:8088/sante
    expect:
      contains: '"statut": "ok"'
  - name: "L'historique garde la trace des trois révisions au moins"
    run: |-
      kubectl -n memo rollout history deployment/memo | grep -cE '^[0-9]+ '
    expect:
      gt: 2
hints:
  - "rollout undo revient à la révision précédente ; --to-revision=N vers une révision précise."
---

Déploie une version qui n'existe pas :

```bash
cd ~/memo-k8s
mkdir -p rapports
kubectl -n memo set image deployment/memo memo=memo:9.9.9
kubectl -n memo annotate deployment/memo kubernetes.io/change-cause="Version 9.9.9 (erreur)" --overwrite
sleep 20
kubectl -n memo get pods -l app=memo | tee rapports/panne.txt        # ErrImagePull / ImagePullBackOff
kubectl -n memo rollout status deployment/memo --timeout=10s         # bloqué
```

Reviens en arrière :

```bash
kubectl -n memo rollout undo deployment/memo
kubectl -n memo rollout status deployment/memo
kubectl -n memo rollout history deployment/memo
curl -s -H 'Host: memo.localhost' http://127.0.0.1:8088/sante; echo
```
