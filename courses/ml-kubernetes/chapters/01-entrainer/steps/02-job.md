---
title: Un Job, puis un CronJob
points: 40
checks:
  - name: "La version 1 du modèle, entraînée sur prets.csv, est dans le registre du cluster"
    run: |-
      r=$(curl -s "http://127.0.0.1:5030/api/2.0/mlflow/model-versions/get?name=risque-credit&version=1" | python3 -c "import json, sys; print(json.load(sys.stdin)['model_version']['run_id'])"); curl -s "http://127.0.0.1:5030/api/2.0/mlflow/runs/get?run_id=$r" | python3 -c "import json, sys; print({p['key']: p['value'] for p in json.load(sys.stdin)['run']['data']['params']}['donnees'])"
    expect:
      equals: "donnees/prets.csv"
  - name: "Le CronJob reentrainement tourne chaque dimanche à 3 h, jamais deux fois en même temps"
    run: |-
      kubectl --context kind-kori -n kori get cronjob reentrainement -o jsonpath='{.spec.schedule} | {.spec.concurrencyPolicy}'
    expect:
      matches: "^0 3 \\* \\* (0|7|SUN|sun) \\| (Forbid|Replace)$"
  - name: "Lancé une fois à la main, il a produit la version 2, entraînée sur prets_v2.csv"
    run: |-
      r=$(curl -s "http://127.0.0.1:5030/api/2.0/mlflow/model-versions/get?name=risque-credit&version=2" | python3 -c "import json, sys; print(json.load(sys.stdin)['model_version']['run_id'])"); curl -s "http://127.0.0.1:5030/api/2.0/mlflow/runs/get?run_id=$r" | python3 -c "import json, sys; print({p['key']: p['value'] for p in json.load(sys.stdin)['run']['data']['params']}['donnees'])"
    expect:
      equals: "donnees/prets_v2.csv"
hints:
  - "Le Job utilise generateName : il se crée avec kubectl create, pas kubectl apply (chaque création est un nouvel entraînement)."
  - "Le format de cron : minute heure jour-du-mois mois jour-de-la-semaine. Dimanche vaut 0."
  - "Des versions en trop ou dans le désordre ? Repars d'un registre vide : kubectl -n kori delete deployment mlflow, puis pvc mlflow, et réapplique k8s/mlflow.yaml."
---

Le Job, dans `entrainement/job.yaml` :

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  generateName: entrainement-
  namespace: kori
  labels: { app: entrainement }
spec:
  backoffLimit: 2
  activeDeadlineSeconds: 900
  template:
    metadata:
      labels: { app: entrainement }
    spec:
      restartPolicy: Never
      containers:
        - name: entrainer
          image: kori-outils:1.0.0
          args: [python, entrainer.py, --donnees, donnees/prets.csv]
          env: [{ name: MLFLOW_TRACKING_URI, value: "http://mlflow:5000" }]
          resources:
            requests: { cpu: 250m, memory: 512Mi }
            limits: { memory: 1Gi }
```

```bash
cd ~/kori-k8s
job=$(kubectl create -f entrainement/job.yaml -o name)
kubectl -n kori wait --for=condition=complete "$job" --timeout=5m
kubectl -n kori logs "$job" | tail -n 2
```

`generateName` donne un nom unique à chaque entraînement : tu gardes la trace de tous. Ouvre http://127.0.0.1:5030 : la version 1 du modèle est là, avec ses paramètres et l'empreinte de ses données.

La saison sèche est passée, et `prets_v2.csv` contient l'historique plus ces nouveaux prêts. Planifie le réentraînement dans `k8s/reentrainement.yaml`. **Deux lignes sont à corriger** :

```yaml
apiVersion: batch/v1
kind: CronJob
metadata:
  name: reentrainement
  namespace: kori
spec:
  schedule: "0 0 1 1 *"            # à toi : chaque dimanche à 3 h
  concurrencyPolicy: Allow         # à toi : jamais deux réentraînements à la fois
  successfulJobsHistoryLimit: 3
  failedJobsHistoryLimit: 3
  jobTemplate:
    spec:
      backoffLimit: 2
      activeDeadlineSeconds: 900
      template:
        metadata:
          labels: { app: entrainement }
        spec:
          restartPolicy: Never
          containers:
            - name: entrainer
              image: kori-outils:1.0.0
              args: [python, entrainer.py, --donnees, donnees/prets_v2.csv]
              env: [{ name: MLFLOW_TRACKING_URI, value: "http://mlflow:5000" }]
              resources:
                requests: { cpu: 250m, memory: 512Mi }
                limits: { memory: 1Gi }
```

N'attends pas dimanche pour savoir s'il marche : lance-le une fois à la main.

```bash
cd ~/kori-k8s
kubectl apply -f k8s/reentrainement.yaml
kubectl -n kori create job --from=cronjob/reentrainement reentrainement-essai
kubectl -n kori wait --for=condition=complete job/reentrainement-essai --timeout=5m
kubectl -n kori logs job/reentrainement-essai | tail -n 2
```

Une version 2 est dans le registre, et **rien n'a changé en production** : entraîner et livrer sont deux gestes séparés. L'heure d'un CronJob est celle du cluster (UTC, sauf si tu ajoutes `timeZone: Africa/Abidjan`, qui tombe justement sur UTC).
