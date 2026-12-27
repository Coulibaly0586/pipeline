Une solution possible : celle du banc d'essai, appliquée et vérifiée automatiquement à chaque modification du cours. La tienne peut être différente et tout aussi juste : ce sont les vérifications qui comptent.

## Les choix importants

- `restricted` impose les quatre réglages du conteneur ; `runAsUser: 10001` satisfait `runAsNonRoot`.
- `maxUnavailable: 0` et un PodDisruptionBudget `minAvailable: 2` : ni mise à jour ni maintenance ne descendent sous 2 pods.
- `ScheduleAnyway` répartit les pods sans bloquer un drain.

## Les fichiers

`manifests/projet/01-base.yaml` :

```yaml
# Solution de référence du projet final (le cours ne donne pas de solution : le banc en a une)
# Parties 1 et 2 : namespace restricted, ConfigMap, Deployment, Service, HTTPRoute
apiVersion: v1
kind: Namespace
metadata:
  name: projet
  labels:
    pod-security.kubernetes.io/enforce: restricted
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: memo-config
  namespace: projet
data:
  MEMO_ENV: production
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: memo
  namespace: projet
spec:
  replicas: 3
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 0
      maxSurge: 1
  selector:
    matchLabels:
      app: memo
  template:
    metadata:
      labels:
        app: memo
    spec:
      enableServiceLinks: false
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
        seccompProfile:
          type: RuntimeDefault
      topologySpreadConstraints:
        - maxSkew: 1
          topologyKey: kubernetes.io/hostname
          whenUnsatisfiable: ScheduleAnyway   # comme au chapitre 2 : ne bloque ni le 3e réplica, ni un drain
          labelSelector:
            matchLabels:
              app: memo
      containers:
        - name: memo
          image: memo:1.1.0
          ports:
            - containerPort: 8080
          envFrom:
            - configMapRef:
                name: memo-config
          securityContext:
            allowPrivilegeEscalation: false
            capabilities:
              drop: ["ALL"]
          readinessProbe:
            httpGet:
              path: /sante
              port: 8080
          livenessProbe:
            httpGet:
              path: /sante
              port: 8080
          resources:
            requests:
              cpu: 50m
              memory: 64Mi
            limits:
              memory: 128Mi
---
apiVersion: v1
kind: Service
metadata:
  name: memo
  namespace: projet
spec:
  selector:
    app: memo
  ports:
    - port: 80
      targetPort: 8080
---
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: memo
  namespace: projet
spec:
  parentRefs:
    - name: traefik-gateway
      namespace: traefik
  hostnames:
    - projet.localhost
  rules:
    - backendRefs:
        - name: memo
          port: 80
```

`manifests/projet/02-production.yaml` :

```yaml
# Solution de référence du projet final, partie 3 : PodDisruptionBudget et NetworkPolicy
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: memo
  namespace: projet
spec:
  minAvailable: 2
  selector:
    matchLabels:
      app: memo
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: memo-isolement
  namespace: projet
spec:
  podSelector:
    matchLabels:
      app: memo
  policyTypes: [Ingress]
  ingress:
    - from:
        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: traefik
```
