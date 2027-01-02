---
title: Le cluster et le registre
points: 40
checks:
  - name: "Le cluster kori est prêt (contexte kind-kori)"
    run: |-
      kubectl --context kind-kori get nodes --no-headers | grep -cw Ready
    expect:
      equals: "1"
  - name: "Les images kori-api:1.0.0 et kori-outils:1.0.0 sont chargées dans le cluster"
    run: |-
      docker exec kori-control-plane crictl images | grep -cE "library/kori-(api|outils) +1\.0\.0"
    expect:
      equals: "2"
  - name: "MLflow tourne dans le cluster, et répond sur 127.0.0.1:5030"
    run: |-
      echo "$(kubectl --context kind-kori -n kori get deploy mlflow -o jsonpath='{.status.readyReplicas}') $(curl -s http://127.0.0.1:5030/health)"
    expect:
      equals: "1 OK"
  - name: "Ses données sont sur un volume (PersistentVolumeClaim lié), et sa mémoire est limitée"
    run: |-
      echo "$(kubectl --context kind-kori -n kori get pvc mlflow -o jsonpath='{.status.phase}') $(kubectl --context kind-kori -n kori get deploy mlflow -o jsonpath='{.spec.template.spec.containers[0].resources.limits.memory}')"
    expect:
      matches: "^Bound [0-9]+[GM]i$"
hints:
  - "ErrImageNeverPull ou ImagePullBackOff sur kori-… : l'image n'est pas dans le cluster. kind load docker-image … --name kori."
  - "Le premier démarrage de MLflow télécharge une image lourde : suis-le avec kubectl -n kori get pods -w."
  - "« Invalid Host header » : --allowed-hosts doit contenir le nom du Service (mlflow:5000) et l'adresse depuis ta machine (127.0.0.1:5030)."
---

Si tu as suivi le cours **Kubernetes**, `kind` et `kubectl` sont déjà installés. Sinon, reprends son chapitre 1. Compte 5 Go de mémoire libre pour tout le cours.

Récupère le projet (l'API de Kori et ses outils, déjà écrits : ici, on travaille le cluster) :

```bash
mkdir -p ~/kori-k8s/k8s && cd ~/kori-k8s
git clone --depth 1 --filter=blob:none --sparse https://github.com/Coulibaly0586/pipeline.git /tmp/pipeline
git -C /tmp/pipeline sparse-checkout set projets/ml-kubernetes
cp -r /tmp/pipeline/projets/ml-kubernetes/api /tmp/pipeline/projets/ml-kubernetes/outils . && rm -rf /tmp/pipeline
```

`kind.yaml`, un cluster d'un nœud et trois ports publiés sur ta machine :

```yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
name: kori
nodes:
  - role: control-plane
    extraPortMappings:
      - { containerPort: 30030, hostPort: 8030, listenAddress: 127.0.0.1 }   # l'API de scoring
      - { containerPort: 30050, hostPort: 5030, listenAddress: 127.0.0.1 }   # MLflow
      - { containerPort: 30090, hostPort: 9098, listenAddress: 127.0.0.1 }   # Prometheus
```

```bash
cd ~/kori-k8s
kind create cluster --config kind.yaml --wait 120s
docker build -t kori-api:1.0.0 api
docker build -t kori-outils:1.0.0 outils
kind load docker-image kori-api:1.0.0 kori-outils:1.0.0 --name kori
kubectl create namespace kori
```

Le registre, `k8s/mlflow.yaml` :

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: mlflow
  namespace: kori
spec:
  accessModes: [ReadWriteOnce]
  resources:
    requests:
      storage: 2Gi
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mlflow
  namespace: kori
spec:
  replicas: 1
  strategy:
    type: Recreate          # une base SQLite : jamais deux MLflow à la fois sur le même volume
  selector:
    matchLabels: { app: mlflow }
  template:
    metadata:
      labels: { app: mlflow }
    spec:
      enableServiceLinks: false      # sinon le Service « mlflow » injecte MLFLOW_PORT=tcp://… dans le conteneur
      containers:
        - name: mlflow
          image: ghcr.io/mlflow/mlflow:v3.19.0
          command: [mlflow, server, --host, 0.0.0.0, --port, "5000", --workers, "1",
                    --backend-store-uri, "sqlite:////mlflow/mlflow.db",
                    --artifacts-destination, /mlflow/artefacts,
                    --allowed-hosts, "mlflow:5000,127.0.0.1:5030,localhost:5030"]
          env: [{ name: MLFLOW_SERVER_ENABLE_JOB_EXECUTION, value: "false" }]     # pas de travaux en arrière-plan : moins de mémoire
          ports: [{ containerPort: 5000 }]
          startupProbe:
            tcpSocket: { port: 5000 }
            periodSeconds: 5
            failureThreshold: 40     # la première fois, MLflow crée sa base : jusqu'à 200 s
          readinessProbe:
            tcpSocket: { port: 5000 }
          resources:
            requests: { cpu: 100m, memory: 512Mi }
            limits: { memory: 1Gi }
          volumeMounts: [{ name: donnees, mountPath: /mlflow }]
      volumes:
        - name: donnees
          persistentVolumeClaim: { claimName: mlflow }
---
apiVersion: v1
kind: Service
metadata:
  name: mlflow
  namespace: kori
spec:
  type: NodePort
  selector: { app: mlflow }
  ports: [{ port: 5000, targetPort: 5000, nodePort: 30050 }]
```

```bash
cd ~/kori-k8s
kubectl apply -f k8s/mlflow.yaml
kubectl -n kori rollout status deployment/mlflow --timeout=5m
curl --retry 10 --retry-delay 2 --retry-all-errors http://127.0.0.1:5030/health     # le réseau suit de peu le démarrage du pod
```

Deux détails qui évitent des heures de recherche :

- `enableServiceLinks: false` : pour chaque Service, Kubernetes injecte des variables d'environnement dans les pods. Un Service nommé `mlflow` donne `MLFLOW_PORT=tcp://10.96…`, que MLflow pourrait prendre pour sa propre configuration.
- `strategy: Recreate` : une mise à jour progressive ferait tourner deux MLflow sur la même base SQLite. En production, on mettrait PostgreSQL derrière MLflow.
