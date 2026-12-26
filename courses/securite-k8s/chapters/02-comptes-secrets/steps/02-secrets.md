---
title: Un Secret, et qui peut le lire
points: 40
checks:
  - name: "Le Secret memo-jeton existe"
    run: |-
      kubectl --context kind-secu -n memo get secret memo-jeton -o jsonpath='{.type}'
    expect:
      equals: "Opaque"
  - name: "Le compte de Mémo ne peut pas lire les Secrets"
    run: |-
      kubectl --context kind-secu auth can-i get secrets -n memo --as=system:serviceaccount:memo:memo
    expect:
      equals: "no"
  - name: "Le compte « lecteur » lit les ConfigMaps, mais pas les Secrets"
    run: |-
      echo "$(kubectl --context kind-secu auth can-i list configmaps -n memo --as=system:serviceaccount:memo:lecteur) $(kubectl --context kind-secu auth can-i list secrets -n memo --as=system:serviceaccount:memo:lecteur)"
    expect:
      equals: "yes no"
hints:
  - "kubectl auth can-i … --as=system:serviceaccount:<namespace>:<compte> teste les droits d'un compte."
  - "can-i répond « no » avec un code de sortie 1 : c'est normal."
---

Un Secret, et la preuve qu'il n'est pas chiffré :

```bash
kubectl -n memo create secret generic memo-jeton --from-literal=jeton="$(openssl rand -hex 16)"
kubectl -n memo get secret memo-jeton -o yaml                         # data.jeton : du base64
kubectl -n memo get secret memo-jeton -o jsonpath='{.data.jeton}' | base64 -d; echo   # en clair
```

Un compte pour un outil de supervision qui doit lire la configuration, **pas** les secrets, `lecteur.yaml` :

```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: lecteur
  namespace: memo
automountServiceAccountToken: false
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: lire-configmaps
  namespace: memo
rules:
  - apiGroups: [""]
    resources: ["configmaps"]
    verbs: ["get", "list", "watch"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: lecteur-lire-configmaps
  namespace: memo
subjects:
  - kind: ServiceAccount
    name: lecteur
    namespace: memo
roleRef:
  kind: Role
  name: lire-configmaps
  apiGroup: rbac.authorization.k8s.io
```

```bash
kubectl apply -f lecteur.yaml
kubectl auth can-i list configmaps -n memo --as=system:serviceaccount:memo:lecteur   # yes
kubectl auth can-i list secrets -n memo --as=system:serviceaccount:memo:lecteur      # no
kubectl auth can-i --list -n memo --as=system:serviceaccount:memo:memo               # presque rien
```
