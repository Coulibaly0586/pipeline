---
title: Créer le Service de Mémo
points: 25
checks:
  - name: "Le Service memo pointe vers les deux pods"
    run: |-
      kubectl -n memo get endpointslices -l kubernetes.io/service-name=memo -o jsonpath='{range .items[*].endpoints[*]}{.addresses[0]}{"\n"}{end}' | grep -c .
    expect:
      equals: "2"
  - name: "Il répond depuis l'intérieur du cluster, par son nom DNS"
    run: |-
      kubectl -n memo delete pod test-dns --ignore-not-found > /dev/null 2>&1; kubectl -n memo run test-dns --restart=Never --image=busybox:1.37 -- sh -c 'wget -qO- -T 5 http://memo.memo.svc.cluster.local/sante || echo injoignable' > /dev/null && kubectl -n memo wait --for=jsonpath='{.status.phase}'=Succeeded pod/test-dns --timeout=3m > /dev/null 2>&1; kubectl -n memo logs test-dns; kubectl -n memo delete pod test-dns --wait=false > /dev/null 2>&1
    expect:
      contains: '"statut": "ok"'
hints:
  - "Aucun endpoint ? Le selector du Service doit correspondre exactement aux étiquettes des pods (app: memo)."
---

`~/memo-k8s/manifests/service.yaml` :

```yaml
apiVersion: v1
kind: Service
metadata:
  name: memo
  namespace: memo
spec:
  selector:
    app: memo
  ports:
    - port: 80
      targetPort: 8080
```

```bash
cd ~/memo-k8s
nano manifests/service.yaml
kubectl apply -f manifests/service.yaml
kubectl -n memo get service,endpointslices
kubectl -n memo run test-dns --rm -i --restart=Never --pod-running-timeout=3m --image=busybox:1.37 -- wget -qO- http://memo/sante
```
