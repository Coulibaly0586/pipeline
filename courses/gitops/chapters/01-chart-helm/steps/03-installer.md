---
title: Installer la release
points: 25
checks:
  - name: "La release memo est déployée dans le namespace memo"
    run: |-
      helm --kube-context kind-gitops status memo -n memo
    expect:
      contains: "STATUS: deployed"
  - name: "Mémo répond, via le NodePort, sur le port 8090 de la VM"
    run: |-
      curl -s http://127.0.0.1:8090/sante
    expect:
      contains: "\"statut\": \"ok\""
hints:
  - "kubectl -n memo get pods ; kubectl -n memo describe pod … si un pod ne démarre pas."
  - "ErrImageNeverPull ou ImagePullBackOff : l'image n'est pas chargée dans kind (kind load docker-image)."
---

```bash
helm install memo charts/memo -n memo --create-namespace
helm list -A
kubectl -n memo get pods,svc
kubectl -n memo rollout status deployment/memo
curl -s http://127.0.0.1:8090/sante
```

Helm a créé une **release** : `helm history memo -n memo` montre sa première révision.
