---
title: Tout remplacer, sans perdre une demande
points: 40
checks:
  - name: "60 secondes de trafic pendant le remplacement des pods : aucune erreur"
    run: |-
      kubectl --context kind-kori -n kori logs job/sans-coupure | grep -E "^[0-9]+ demandes" | awk '{ n += $1; e += $3 } END { print (n > 300 && e == 0) ? "aucune erreur" : n " demandes, " e " erreurs" }'
    expect:
      equals: "aucune erreur"
  - name: "Les pods sont remplacés un par un, jamais en dessous du compte, avec un délai avant l'arrêt"
    run: |-
      kubectl --context kind-kori -n kori get deploy kori-api -o jsonpath='{.spec.strategy.rollingUpdate.maxUnavailable} {.spec.template.spec.containers[0].lifecycle.preStop.sleep.seconds}'
    expect:
      matches: "^0 [1-9][0-9]*$"
  - name: "Un PodDisruptionBudget garde au moins un pod de l'API pendant une maintenance"
    run: |-
      kubectl --context kind-kori -n kori get pdb kori-api -o jsonpath='{.spec.selector.matchLabels.app} {.spec.minAvailable} {.status.currentHealthy}'
    expect:
      matches: "^kori-api [1-9][0-9]*%? [2-9]$"
hints:
  - "Le Job sans-coupure existe déjà ? kubectl -n kori delete job sans-coupure, puis recommence : un Job ne se modifie pas."
  - "Des erreurs « Connection refused » : le pod s'arrête avant d'être retiré du Service. C'est le rôle de preStop."
  - "Le PodDisruptionBudget : apiVersion policy/v1, un selector (les labels des pods) et minAvailable."
---

Une livraison « sans coupure » ne se décrète pas, elle se mesure. `charge/sans-coupure.yaml` envoie 20 demandes par seconde depuis le cluster, pendant une minute, et échoue à la moindre erreur :

```yaml
apiVersion: batch/v1
kind: Job
metadata: { name: sans-coupure, namespace: kori }
spec:
  backoffLimit: 0
  template:
    metadata: { labels: { app: sans-coupure } }
    spec:
      restartPolicy: Never
      containers:
        - name: trafic
          image: kori-outils:1.0.0
          args: [python, trafic.py, --clients, "4", --par-seconde, "20", --duree, "60"]
```

Pendant que le trafic passe, remplace **tous** les pods :

```bash
cd ~/kori-k8s
kubectl apply -f charge/sans-coupure.yaml
kubectl -n kori wait --for=jsonpath='{.status.ready}'=1 job/sans-coupure --timeout=60s
kubectl -n kori rollout restart deployment/kori-api
kubectl -n kori rollout status deployment/kori-api --timeout=5m
kubectl -n kori wait --for=condition=complete job/sans-coupure --timeout=3m
kubectl -n kori logs job/sans-coupure
```

Attendu : environ 1 200 demandes, **0 erreur**. Pour voir ce que chaque réglage apporte, retire `lifecycle` et recommence (puis remets-le).

**À toi** : écris `k8s/pdb.yaml`, un PodDisruptionBudget `kori-api` qui garde au moins **un** pod disponible pendant une maintenance, et applique-le.
