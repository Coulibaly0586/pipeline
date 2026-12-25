---
title: Injecter la configuration dans les pods
points: 40
checks:
  - name: "Les pods reçoivent MEMO_ENV depuis la ConfigMap"
    run: |-
      kubectl -n memo exec deploy/memo -- printenv MEMO_ENV
    expect:
      equals: "formation"
  - name: "Ils reçoivent la clé d'API depuis le Secret"
    run: |-
      kubectl -n memo exec deploy/memo -- sh -c 'test -n "$MEMO_API_KEY" && echo présente'
    expect:
      equals: "présente"
  - name: "Le Deployment référence le Secret, sans en contenir la valeur"
    run: |-
      kubectl -n memo get deployment memo -o jsonpath='{.spec.template.spec.containers[0].env[0].valueFrom.secretKeyRef.name}'
    expect:
      equals: "memo-secret"
hints:
  - "kubectl apply sur le Deployment modifié déclenche une mise à jour progressive : les nouveaux pods ont les variables."
---

Dans `manifests/deployment.yaml`, ajoute au conteneur `memo` (au même niveau que `image:`) :

```yaml
          envFrom:
            - configMapRef:
                name: memo-config
          env:
            - name: MEMO_API_KEY
              valueFrom:
                secretKeyRef:
                  name: memo-secret
                  key: MEMO_API_KEY
```

```bash
cd ~/memo-k8s
nano manifests/deployment.yaml
kubectl apply -f manifests/deployment.yaml
kubectl -n memo rollout status deployment/memo
kubectl -n memo exec deploy/memo -- printenv MEMO_ENV MEMO_DATA_DIR
```
