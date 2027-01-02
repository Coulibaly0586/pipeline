---
title: Sous la charge
points: 40
checks:
  - name: "Pendant la charge, le HPA est monté à au moins 4 pods (mesures/hpa.txt)"
    run: |-
      awk '/^kori-api/ { if ($(NF-1) + 0 > m) m = $(NF-1) + 0 } END { print m + 0 }' mesures/hpa.txt
    expect:
      gt: 3
  - name: "La charge est passée sans erreur : le bilan est dans mesures/charge.txt"
    run: |-
      grep -E "^[0-9]+ demandes" mesures/charge.txt | awk '{ n += $1; e += $3 } END { print (n > 1000 && e == 0) ? "sans erreur" : n " demandes, " e " erreurs" }'
    expect:
      equals: "sans erreur"
hints:
  - "Le HPA ne bouge pas : il relève ses mesures toutes les 15 secondes, et metrics-server aussi. Compte 30 à 60 secondes."
  - "Des pods Pending : ta machine n'a pas assez de CPU à réserver. kubectl -n kori describe pod … le dit (Insufficient cpu)."
  - "mesures/hpa.txt ne contient que 2 pods : le relevé s'est arrêté trop tôt, relance la charge et le relevé ensemble."
---

`charge/charge.yaml` : 20 clients qui demandent aussi vite que possible, pendant deux minutes.

```yaml
apiVersion: batch/v1
kind: Job
metadata: { generateName: charge-, namespace: kori }
spec:
  backoffLimit: 0
  template:
    metadata: { labels: { app: charge } }
    spec:
      restartPolicy: Never
      containers:
        - name: charge
          image: kori-outils:1.0.0
          args: [python, trafic.py, --clients, "20", --duree, "120"]
```

Lance la charge, et relève le HPA pendant qu'elle dure :

```bash
cd ~/kori-k8s && mkdir -p mesures
job=$(kubectl create -f charge/charge.yaml -o name)
for i in $(seq 13); do kubectl -n kori get hpa kori-api --no-headers; sleep 10; done | tee mesures/hpa.txt
kubectl -n kori wait --for=condition=complete "$job" --timeout=2m
kubectl -n kori logs "$job" | tee mesures/charge.txt
```

Compare les deux lignes du bilan, une par minute. Sur la machine qui a servi à écrire ce cours :

```text
4635 demandes, 0 erreurs, p95 676 ms, refus 14 %, servies par : v1 100 %
8464 demandes, 0 erreurs, p95 331 ms, refus 14 %, servies par : v1 100 %
```

La première minute, l'API a 2 pods et les demandes attendent ; la seconde, elle en a 5 : presque deux fois plus de demandes servies, une latence divisée par deux. Tes chiffres dépendent de ta machine, c'est l'**écart** qui compte.

Attends encore deux minutes et relance `kubectl -n kori get hpa` : l'API est revenue à 2 pods.
