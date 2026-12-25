---
title: Un compte de service en lecture seule
points: 40
checks:
  - name: "Le compte lecteur peut lister les pods de memo"
    run: |-
      kubectl auth can-i list pods -n memo --as=system:serviceaccount:memo:lecteur
    expect:
      equals: "yes"
  - name: "Il ne peut pas les supprimer"
    run: |-
      kubectl auth can-i delete pods -n memo --as=system:serviceaccount:memo:lecteur
    expect:
      equals: "no"
  - name: "Il ne peut pas lire les Secrets"
    run: |-
      kubectl auth can-i get secrets -n memo --as=system:serviceaccount:memo:lecteur
    expect:
      equals: "no"
hints:
  - "kubectl auth can-i renvoie un code non nul quand la réponse est no : c'est normal."
---

`~/memo-k8s/manifests/rbac.yaml` :

```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: lecteur
  namespace: memo
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: lecture-pods
  namespace: memo
rules:
  - apiGroups: [""]
    resources: [pods, pods/log]
    verbs: [get, list, watch]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: lecteur-lecture-pods
  namespace: memo
subjects:
  - kind: ServiceAccount
    name: lecteur
    namespace: memo
roleRef:
  kind: Role
  name: lecture-pods
  apiGroup: rbac.authorization.k8s.io
```

```bash
cd ~/memo-k8s
nano manifests/rbac.yaml
kubectl apply -f manifests/rbac.yaml
for verbe in "list pods" "delete pods" "get secrets"; do
  echo "$verbe : $(kubectl auth can-i $verbe -n memo --as=system:serviceaccount:memo:lecteur)"
done
```
