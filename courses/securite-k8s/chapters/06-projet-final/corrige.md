Une solution possible : celle du banc d'essai, appliquée et vérifiée automatiquement à chaque modification du cours. La tienne peut être différente et tout aussi juste : ce sont les vérifications qui comptent.

## Les choix importants

- Le namespace impose `restricted` ; le Deployment est déjà conforme, système de fichiers en lecture seule compris.
- La politique cible le seul namespace `paiement` et s'applique aussi aux Deployments (`autogen`).
- Le Role ne donne que les Deployments : ni Secrets, ni RoleBindings, rien hors du namespace.

## Les fichiers

`paiement/paiement.yaml` :

```yaml
# Solution de référence du projet final Sécurité de Kubernetes (le cours n'en donne pas : le banc en a une)
apiVersion: v1
kind: Namespace
metadata:
  name: paiement
  labels:
    pod-security.kubernetes.io/enforce: restricted
    pod-security.kubernetes.io/warn: restricted
---
apiVersion: v1
kind: ServiceAccount
metadata:
  name: paiement
  namespace: paiement
automountServiceAccountToken: false
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: paiement
  namespace: paiement
spec:
  replicas: 1
  selector:
    matchLabels:
      app: paiement
  template:
    metadata:
      labels:
        app: paiement
    spec:
      serviceAccountName: paiement
      enableServiceLinks: false
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
        runAsGroup: 10001
        fsGroup: 10001
        seccompProfile:
          type: RuntimeDefault
      containers:
        - name: memo
          image: memo:2.0.0
          imagePullPolicy: IfNotPresent
          ports:
            - containerPort: 8080
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities:
              drop: ["ALL"]
          resources:
            requests:
              cpu: 50m
              memory: 32Mi
            limits:
              memory: 64Mi
          volumeMounts:
            - name: donnees
              mountPath: /app/data
      volumes:
        - name: donnees
          emptyDir: {}
---
apiVersion: v1
kind: Service
metadata:
  name: paiement
  namespace: paiement
spec:
  selector:
    app: paiement
  ports:
    - port: 80
      targetPort: 8080
```

`paiement/garde-fous.yaml` :

```yaml
# Politique Kyverno et NetworkPolicy du namespace paiement
apiVersion: policies.kyverno.io/v1
kind: ValidatingPolicy
metadata:
  name: paiement-lecture-seule
spec:
  validationActions: [Deny]
  matchConstraints:
    namespaceSelector:
      matchLabels:
        kubernetes.io/metadata.name: paiement
    resourceRules:
      - apiGroups: [""]
        apiVersions: [v1]
        operations: [CREATE, UPDATE]
        resources: [pods]
  autogen:
    podControllers:
      controllers: [deployments]
  validations:
    - expression: >-
        object.spec.containers.all(c, has(c.securityContext)
        && has(c.securityContext.readOnlyRootFilesystem)
        && c.securityContext.readOnlyRootFilesystem == true)
      message: "Dans paiement, chaque conteneur doit avoir un système de fichiers en lecture seule (readOnlyRootFilesystem: true)."
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: entree-depuis-paiement-seulement
  namespace: paiement
spec:
  podSelector: {}
  policyTypes: [Ingress]
  ingress:
    - from:
        - podSelector: {}
```

`paiement/deployeur.yaml` :

```yaml
# Le compte de déploiement de l'équipe paiement, aux droits minimaux
apiVersion: v1
kind: ServiceAccount
metadata:
  name: deployeur
  namespace: paiement
automountServiceAccountToken: false
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: deployer
  namespace: paiement
rules:
  - apiGroups: [apps]
    resources: [deployments]
    verbs: [get, list, watch, create, update, patch]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: deployeur-deployer
  namespace: paiement
subjects:
  - kind: ServiceAccount
    name: deployeur
    namespace: paiement
roleRef:
  kind: Role
  name: deployer
  apiGroup: rbac.authorization.k8s.io
```
