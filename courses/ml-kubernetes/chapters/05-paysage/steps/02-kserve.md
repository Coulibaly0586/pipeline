---
title: Kori vu par KServe
points: 40
checks:
  - name: "L'InferenceService risque-credit est accepté par le schéma de KServe"
    run: |-
      kubectl --context kind-kori -n kori get inferenceservice risque-credit -o jsonpath='{.spec.predictor.model.modelFormat.name} {.spec.predictor.model.storageUri}'
    expect:
      matches: "^mlflow s3://kori-modeles/risque-credit/2$"
  - name: "Il reprend les réglages du cours : 4 à 6 pods, 25 % de trafic pour un nouveau modèle"
    run: |-
      kubectl --context kind-kori -n kori get inferenceservice risque-credit -o jsonpath='{.spec.predictor.minReplicas} {.spec.predictor.maxReplicas} {.spec.predictor.canaryTrafficPercent}'
    expect:
      equals: "4 6 25"
  - name: "Le modèle a une demande de CPU et une limite de mémoire"
    run: |-
      kubectl --context kind-kori -n kori get inferenceservice risque-credit -o jsonpath='{.spec.predictor.model.resources.requests.cpu} {.spec.predictor.model.resources.limits.memory}'
    expect:
      matches: "^[0-9]+m? [0-9]+[GM]i$"
hints:
  - "« strict decoding error: unknown field » : une faute de frappe dans un nom de champ. Le schéma te protège."
  - "kubectl explain inferenceservice.spec.predictor --api-version=serving.kserve.io/v1beta1 décrit tous les champs."
  - "minReplicas, maxReplicas et canaryTrafficPercent sont au niveau de predictor, à côté de model."
---

Installe seulement les **définitions** de KServe (ses CRD), sans son contrôleur : Kubernetes saura valider une ressource KServe, et personne ne l'exécutera.

```bash
kubectl apply --server-side -f https://github.com/kserve/kserve/releases/download/v0.21.0/kserve-crds.yaml
until kubectl -n kori get inferenceservices; do sleep 2; done     # le temps que le cluster connaisse ce nouveau type
```

Une ou deux erreurs au début sont normales : le cluster met quelques secondes à apprendre ce type. `No resources found` veut dire que c'est prêt.

**À toi** : complète `paysage/inference.yaml`, pour décrire le service que tu as construit aux chapitres 2 à 4. Le nombre de pods, la part du canari, la demande de CPU et la limite de mémoire reprennent tes réglages.

```yaml
apiVersion: serving.kserve.io/v1beta1
kind: InferenceService
metadata: { name: risque-credit, namespace: kori }
spec:
  predictor:
    # à toi : minReplicas, maxReplicas, canaryTrafficPercent
    model:
      modelFormat: { name: mlflow }
      protocolVersion: v2
      storageUri: s3://kori-modeles/risque-credit/2
      # à toi : resources
```

```bash
cd ~/kori-k8s
kubectl apply -f paysage/inference.yaml
kubectl -n kori get inferenceservice
```

La colonne `READY` reste vide : aucun contrôleur ne lit cette ressource. Compare ces quinze lignes à tes fichiers `api.yaml`, `hpa.yaml` et `rollout.yaml`, et cherche ce qui **manque** : le seuil de refus, et l'analyse qui a arrêté la version 3. KServe répartit le trafic ; juger le modèle reste ton travail.
