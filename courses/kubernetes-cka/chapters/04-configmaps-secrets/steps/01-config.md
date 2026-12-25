---
title: Créer la ConfigMap et le Secret
points: 40
checks:
  - name: "La ConfigMap memo-config définit MEMO_ENV"
    run: |-
      kubectl -n memo get configmap memo-config -o jsonpath='{.data.MEMO_ENV}'
    expect:
      equals: "formation"
  - name: "Le Secret memo-secret contient une clé d'API"
    run: |-
      kubectl -n memo get secret memo-secret -o jsonpath='{.data.MEMO_API_KEY}' | base64 -d | wc -c
    expect:
      gt: 20
  - name: "Aucun Secret n'est écrit dans les manifestes"
    run: |-
      grep -rlE '^kind: Secret' manifests/ | wc -l
    expect:
      equals: "0"
hints:
  - "kubectl create secret … crée l'objet directement dans le cluster : la valeur n'est jamais écrite dans un fichier du dépôt."
---

`~/memo-k8s/manifests/configmap.yaml` :

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: memo-config
  namespace: memo
data:
  MEMO_ENV: formation
  MEMO_DATA_DIR: /data
```

```bash
cd ~/memo-k8s
nano manifests/configmap.yaml
kubectl apply -f manifests/configmap.yaml
kubectl -n memo create secret generic memo-secret --from-literal=MEMO_API_KEY="$(openssl rand -base64 24)"
kubectl -n memo get secret memo-secret -o yaml | grep MEMO_API_KEY       # base64, pas chiffré
kubectl -n memo get secret memo-secret -o jsonpath='{.data.MEMO_API_KEY}' | base64 -d; echo
```
