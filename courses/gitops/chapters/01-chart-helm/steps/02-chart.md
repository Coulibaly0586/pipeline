---
title: Écrire le chart de Mémo
points: 30
checks:
  - name: "Le chart passe helm lint"
    run: |-
      helm lint charts/memo
    expect:
      contains: "0 chart(s) failed"
  - name: "Il génère un Deployment et un Service, avec les sondes de santé"
    run: |-
      helm template memo charts/memo | grep -cE "^kind: (Deployment|Service)$|path: /sante"
    expect:
      equals: "4"
  - name: "Le conteneur ne tourne pas en root"
    run: |-
      helm template memo charts/memo | grep -c "runAsNonRoot: true"
    expect:
      equals: "1"
hints:
  - "helm template affiche les manifestes générés : lis-les avant d'installer."
  - "nindent N ajoute un saut de ligne puis indente de N espaces : indispensable pour insérer un bloc YAML."
---

Le chart, dans `charts/memo/`. D'abord `Chart.yaml` :

```yaml
apiVersion: v2
name: memo
description: Mémo, l'API de notes du parcours Pipeline
type: application
version: 0.1.0          # la version du chart
appVersion: "2.0.0"     # la version de l'application qu'il déploie
```

Les valeurs par défaut, `values.yaml` :

```yaml
replicaCount: 1

image:
  repository: memo
  tag: "2.0.0"
  pullPolicy: IfNotPresent   # image chargée dans kind : pas de registre

# La version affichée par /sante (MEMO_VERSION)
version: "2.0.0"

service:
  nodePort: 30080

resources:
  requests:
    cpu: 50m
    memory: 32Mi
  limits:
    memory: 64Mi
```

Le Deployment, `templates/deployment.yaml` :

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ .Release.Name }}
  labels:
    app.kubernetes.io/name: memo
    app.kubernetes.io/instance: {{ .Release.Name }}
spec:
  replicas: {{ .Values.replicaCount }}
  selector:
    matchLabels:
      app.kubernetes.io/name: memo
      app.kubernetes.io/instance: {{ .Release.Name }}
  template:
    metadata:
      labels:
        app.kubernetes.io/name: memo
        app.kubernetes.io/instance: {{ .Release.Name }}
    spec:
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
      containers:
        - name: memo
          image: "{{ .Values.image.repository }}:{{ .Values.image.tag }}"
          imagePullPolicy: {{ .Values.image.pullPolicy }}
          env:
            - name: MEMO_VERSION
              value: {{ .Values.version | quote }}
          ports:
            - name: http
              containerPort: 8080
          readinessProbe:
            httpGet:
              path: /sante
              port: http
          livenessProbe:
            httpGet:
              path: /sante
              port: http
          resources:
            {{- toYaml .Values.resources | nindent 12 }}
```

Le Service, `templates/service.yaml` : un NodePort, joignable depuis la VM grâce à `kind.yaml`.

```yaml
apiVersion: v1
kind: Service
metadata:
  name: {{ .Release.Name }}
spec:
  type: NodePort
  selector:
    app.kubernetes.io/name: memo
    app.kubernetes.io/instance: {{ .Release.Name }}
  ports:
    - name: http
      port: 80
      targetPort: http
      nodePort: {{ .Values.service.nodePort }}
```

```bash
mkdir -p charts/memo/templates
helm lint charts/memo
helm template memo charts/memo
```
