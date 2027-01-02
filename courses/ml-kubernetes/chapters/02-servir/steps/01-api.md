---
title: L'API et son modèle
points: 40
checks:
  - name: "L'API répond sur 127.0.0.1:8030, et sert la version écrite dans k8s/api.yaml"
    run: |-
      m=$(grep -oE 'KORI_MODELE_VERSION, value: "[0-9]+"' k8s/api.yaml | grep -oE '[0-9]+' | head -n 1); s=$(curl -s http://127.0.0.1:8030/pret | python3 -c "import json, sys; print(json.load(sys.stdin)['version'])"); [ -n "$m" ] && [ "$m" = "$s" ] && echo "version du manifeste" || echo "manifeste v$m, API v$s"
    expect:
      equals: "version du manifeste"
  - name: "Au moins deux pods sont prêts"
    run: |-
      kubectl --context kind-kori -n kori get pods -l app=kori-api -o jsonpath='{range .items[*]}{.status.conditions[?(@.type=="Ready")].status}{"\n"}{end}' | grep -c True
    expect:
      gt: 1
  - name: "Le modèle est téléchargé par un init container, et l'API le lit en lecture seule"
    run: |-
      kubectl --context kind-kori -n kori get deploy kori-api -o jsonpath='{.spec.template.spec.initContainers[0].command[1]} {.spec.template.spec.containers[0].volumeMounts[?(@.mountPath=="/modele")].readOnly}'
    expect:
      equals: "telecharger.py true"
  - name: "Les trois sondes sont là, et la sonde de vie ne dépend pas du modèle (/sante)"
    run: |-
      kubectl --context kind-kori -n kori get deploy kori-api -o jsonpath='{.spec.template.spec.containers[0].startupProbe.httpGet.path} {.spec.template.spec.containers[0].readinessProbe.httpGet.path} {.spec.template.spec.containers[0].livenessProbe.httpGet.path}'
    expect:
      equals: "/pret /pret /sante"
  - name: "Une demande de prêt reçoit une décision"
    run: |-
      curl -s -X POST http://127.0.0.1:8030/predire -H 'Content-Type: application/json' -d '{"age": 35, "ville": "Man", "secteur_activite": "Commerce", "revenu_mensuel_fcfa": 250000, "montant_pret_fcfa": 300000, "duree_mois": 12, "prets_anterieurs": 3, "groupe_solidaire": "Oui"}' | python3 -c "import json, sys; print(json.load(sys.stdin)['decision'])"
    expect:
      matches: "^(accord|refus)$"
hints:
  - "Init:CrashLoopBackOff : lis les journaux de l'init container, kubectl -n kori logs deployment/kori-api -c modele."
  - "« Registered Model with name=risque-credit not found » : l'entraînement du chapitre 1 n'a pas tourné dans ce registre."
  - "CreateContainerConfigError avec runAsNonRoot : l'image doit tourner avec un UID numérique, ici 10001."
---

`k8s/api.yaml` :

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: kori-api
  namespace: kori
spec:
  replicas: 2
  selector:
    matchLabels: { app: kori-api }
  strategy:
    rollingUpdate: { maxUnavailable: 0, maxSurge: 1 }
  template:
    metadata:
      labels: { app: kori-api }
    spec:
      securityContext: { runAsNonRoot: true, runAsUser: 10001, fsGroup: 10001 }
      initContainers:
        - name: modele
          image: kori-api:1.0.0
          command: [python, telecharger.py]
          env: &env                  # les mêmes variables pour les deux conteneurs
            - { name: KORI_MODELE_VERSION, value: "1" }
            - { name: MLFLOW_TRACKING_URI, value: "http://mlflow:5000" }
          volumeMounts: [{ name: modele, mountPath: /modele }]
      containers:
        - name: api
          image: kori-api:1.0.0
          env: *env
          ports: [{ name: http, containerPort: 8000 }]
          startupProbe:
            httpGet: { path: /pret, port: http }
            periodSeconds: 2
            failureThreshold: 60
          readinessProbe:
            httpGet: { path: /pret, port: http }
            periodSeconds: 5
          livenessProbe:
            httpGet: { path: /sante, port: http }
            periodSeconds: 10
            timeoutSeconds: 5
          lifecycle:
            preStop: { sleep: { seconds: 5 } }
          resources:
            requests: { cpu: 100m, memory: 300Mi }
            limits: { memory: 600Mi }
          volumeMounts: [{ name: modele, mountPath: /modele, readOnly: true }]
      volumes: [{ name: modele, emptyDir: {} }]
---
apiVersion: v1
kind: Service
metadata: { name: kori-api, namespace: kori }
spec:
  type: NodePort
  selector: { app: kori-api }
  ports: [{ port: 80, targetPort: http, nodePort: 30030 }]
```

`&env` et `*env` sont une ancre YAML : la même liste écrite une seule fois, pour que l'init container et l'API ne puissent pas diverger.

```bash
cd ~/kori-k8s
kubectl apply -f k8s/api.yaml
kubectl -n kori rollout status deployment/kori-api --timeout=5m
kubectl -n kori logs deployment/kori-api -c modele | tail -n 1
curl --retry 10 --retry-delay 2 --retry-all-errors http://127.0.0.1:8030/pret
```

Lis la limite de mémoire avec ce que tu sais du chapitre 1 : l'API utilise environ 200 Mio au repos, la limite est à 600. Il n'y a **pas de limite de CPU**, et c'est voulu : elle ralentirait les pods même quand le nœud est libre. La *demande* (`requests`) suffit à partager équitablement.
