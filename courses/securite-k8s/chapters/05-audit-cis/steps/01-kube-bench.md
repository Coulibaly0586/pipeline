---
title: Lancer kube-bench
points: 40
checks:
  - name: "Le job kube-bench s'est terminé avec succès"
    run: |-
      kubectl --context kind-secu get job kube-bench -o jsonpath='{.status.succeeded}'
    expect:
      equals: "1"
  - name: "Le rapport complet est enregistré dans cis.txt"
    run: |-
      grep -c "== Summary total ==" cis.txt
    expect:
      equals: "1"
  - name: "Le rapport contient des recommandations respectées et d'autres non"
    run: |-
      echo "$(grep -c '^\[PASS\]' cis.txt) $(grep -cE '^\[(FAIL|WARN)\]' cis.txt)"
    expect:
      matches: "^[1-9][0-9]* [1-9][0-9]*$"
hints:
  - "Le job a besoin de lire la configuration du nœud : il monte des dossiers de l'hôte, en lecture seule."
  - "kubectl logs job/kube-bench affiche le rapport ; > cis.txt l'enregistre."
---

kube-bench tourne comme un Job, sur le nœud, en lisant sa configuration. Le manifeste officiel, en version fixe :

```bash
cd ~/memo-secu
kubectl apply -f https://raw.githubusercontent.com/aquasecurity/kube-bench/v0.17.0/job.yaml
kubectl wait --for=condition=Complete job/kube-bench --timeout=5m
kubectl logs job/kube-bench > cis.txt
grep -A6 "== Summary total ==" cis.txt
```

Parcours `cis.txt` : chaque section (plan de contrôle, etcd, nœuds, politiques), puis la liste des recommandations en `FAIL` et `WARN`, chacune avec sa **remédiation**.

```bash
grep -E "^\[(FAIL|WARN)\]" cis.txt | head -20
```
