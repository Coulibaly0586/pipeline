---
title: Du Deployment au Rollout
points: 35
checks:
  - name: "Le contrôleur Argo Rollouts tourne"
    run: |-
      kubectl --context kind-kori -n argo-rollouts get deploy argo-rollouts -o jsonpath='{.status.readyReplicas}'
    expect:
      equals: "1"
  - name: "Un Rollout gère l'API ; le Deployment ne garde que le modèle de pod (0 pod)"
    run: |-
      echo "$(kubectl --context kind-kori -n kori get rollout kori-api -o jsonpath='{.spec.workloadRef.name}') $(kubectl --context kind-kori -n kori get deploy kori-api -o jsonpath='{.spec.replicas}')"
    expect:
      equals: "kori-api 0"
  - name: "Le HPA pilote le Rollout, avec au moins 4 pods"
    run: |-
      kubectl --context kind-kori -n kori get hpa kori-api -o jsonpath='{.spec.scaleTargetRef.kind} {.spec.minReplicas}'
    expect:
      equals: "Rollout 4"
  - name: "Prometheus (127.0.0.1:9098) collecte chaque pod de l'API, avec l'empreinte de sa version"
    run: |-
      curl -s -G http://127.0.0.1:9098/api/v1/query --data-urlencode 'query=count(up{job="kori-api", empreinte!=""} == 1)' | python3 -c "import json, sys; r = json.load(sys.stdin)['data']['result']; print(r[0]['value'][1] if r else 0)"
    expect:
      gt: 3
  - name: "Le trafic continu passe : des prédictions sont servies en ce moment"
    run: |-
      curl -s -G http://127.0.0.1:9098/api/v1/query --data-urlencode 'query=sum(rate(kori_predictions_total[1m])) > bool 5' | python3 -c "import json, sys; r = json.load(sys.stdin)['data']['result']; print(r[0]['value'][1] if r else 'aucune prédiction')"
    expect:
      equals: "1"
hints:
  - "« metadata.annotations: Too long » à l'installation : il faut --server-side, comme pour Argo CD."
  - "Le Rollout reste « Progressing » : il attend ses 4 pods. kubectl -n kori get pods montre ceux qui démarrent."
  - "Prometheus ne trouve aucun pod : sans le Role et le RoleBinding, il n'a pas le droit de lister les pods du namespace."
---

Installe le contrôleur :

```bash
kubectl create namespace argo-rollouts
kubectl apply --server-side -n argo-rollouts -f https://github.com/argoproj/argo-rollouts/releases/download/v1.11.0/install.yaml
kubectl -n argo-rollouts rollout status deployment/argo-rollouts --timeout=5m
```

Un canari se juge sur des mesures : il faut un Prometheus. `k8s/prometheus.yaml` découvre les pods tout seul, et garde l'empreinte que Rollouts pose sur chacun :

```yaml
apiVersion: v1
kind: ServiceAccount
metadata: { name: prometheus, namespace: kori }
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata: { name: prometheus, namespace: kori }
rules:
  - { apiGroups: [""], resources: [pods], verbs: [get, list, watch] }
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata: { name: prometheus, namespace: kori }
roleRef: { apiGroup: rbac.authorization.k8s.io, kind: Role, name: prometheus }
subjects: [{ kind: ServiceAccount, name: prometheus, namespace: kori }]
---
apiVersion: v1
kind: ConfigMap
metadata: { name: prometheus, namespace: kori }
data:
  prometheus.yml: |
    global:
      scrape_interval: 5s
    scrape_configs:
      - job_name: kori-api
        metrics_path: /metrics/
        kubernetes_sd_configs:
          - role: pod
            namespaces: { names: [kori] }
        relabel_configs:
          - { source_labels: [__meta_kubernetes_pod_label_app], regex: kori-api, action: keep }
          - { source_labels: [__meta_kubernetes_pod_container_port_name], regex: http, action: keep }
          - { source_labels: [__meta_kubernetes_pod_name], target_label: pod }
          # Argo Rollouts marque chaque pod de l'empreinte de sa version : c'est ce qui sépare canari et stable
          - { source_labels: [__meta_kubernetes_pod_label_rollouts_pod_template_hash], target_label: empreinte }
---
apiVersion: apps/v1
kind: Deployment
metadata: { name: prometheus, namespace: kori }
spec:
  selector:
    matchLabels: { app: prometheus }
  template:
    metadata:
      labels: { app: prometheus }
    spec:
      serviceAccountName: prometheus
      containers:
        - name: prometheus
          image: prom/prometheus:v3.17.0
          ports: [{ containerPort: 9090 }]
          readinessProbe:
            httpGet: { path: /-/ready, port: 9090 }
          resources:
            requests: { cpu: 50m, memory: 128Mi }
            limits: { memory: 400Mi }
          volumeMounts: [{ name: config, mountPath: /etc/prometheus }]
      volumes:
        - name: config
          configMap: { name: prometheus }
---
apiVersion: v1
kind: Service
metadata: { name: prometheus, namespace: kori }
spec:
  type: NodePort
  selector: { app: prometheus }
  ports: [{ port: 9090, targetPort: 9090, nodePort: 30090 }]
```

Et des clients. `k8s/trafic.yaml` envoie 15 demandes par seconde, sans fin :

```yaml
apiVersion: apps/v1
kind: Deployment
metadata: { name: trafic, namespace: kori }
spec:
  selector:
    matchLabels: { app: trafic }
  template:
    metadata:
      labels: { app: trafic }
    spec:
      terminationGracePeriodSeconds: 1
      containers:
        - name: trafic
          image: kori-outils:1.0.0
          args: [python, trafic.py, --par-seconde, "15"]
          resources:
            requests: { cpu: 50m, memory: 32Mi }
            limits: { memory: 128Mi }
```

Le Rollout, dans `k8s/rollout.yaml`. `workloadRef` lui fait reprendre le modèle de pod du Deployment existant : tu n'as rien à réécrire, et `k8s/api.yaml` reste le fichier à modifier pour livrer.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Rollout
metadata: { name: kori-api, namespace: kori }
spec:
  selector:
    matchLabels: { app: kori-api }
  workloadRef:
    apiVersion: apps/v1
    kind: Deployment
    name: kori-api
    scaleDown: onsuccess
  strategy:
    canary:
      maxSurge: 1
      maxUnavailable: 0
      steps:
        - setWeight: 25
        - analysis:
            templates: [{ templateName: refus-du-canari }]
            args:
              - name: canari
                valueFrom: { podTemplateHashValue: Latest }
        - setWeight: 50
        - pause: { duration: 20s }
---
apiVersion: argoproj.io/v1alpha1
kind: AnalysisTemplate
metadata: { name: refus-du-canari, namespace: kori }
spec:
  args: [{ name: canari }]
  metrics:
    - name: taux-de-refus
      initialDelay: 45s
      interval: 15s
      count: 4
      failureLimit: 1
      successCondition: len(result) > 0 && result[0] <= 0.30
      provider:
        prometheus:
          address: http://prometheus.kori:9090
          query: |
            sum(rate(kori_predictions_total{empreinte="{{args.canari}}", decision="refus"}[1m]))
            / sum(rate(kori_predictions_total{empreinte="{{args.canari}}"}[1m]))
```

Dans `k8s/hpa.yaml`, la cible devient le Rollout, avec au moins 4 pods :

```bash
cd ~/kori-k8s
sed -i 's#apiVersion: apps/v1, kind: Deployment#apiVersion: argoproj.io/v1alpha1, kind: Rollout#; s/minReplicas: 2/minReplicas: 4/; s/maxReplicas: 5/maxReplicas: 6/' k8s/hpa.yaml
kubectl apply -f k8s/prometheus.yaml -f k8s/trafic.yaml
kubectl -n kori rollout status deployment/prometheus --timeout=5m
kubectl apply -f k8s/rollout.yaml -f k8s/hpa.yaml
kubectl -n kori get rollout,deployment,pods
```

Le Rollout démarre ses propres pods, et ne réduit le Deployment à zéro qu'une fois prêt (`scaleDown: onsuccess`) : la migration se fait sans coupure.

Lis la requête de l'`AnalysisTemplate` : la part de refus **des seuls pods du canari**, sur une minute. `len(result) > 0` refuse une réponse vide, et l'adresse est `prometheus.kori`, car le contrôleur vit dans un autre namespace.
