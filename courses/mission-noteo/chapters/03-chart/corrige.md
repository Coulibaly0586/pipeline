## La démarche

Un chart écrit à la main, court, qui respecte chaque exigence de l'équipe plateforme, puis **une** installation manuelle pour le voir tourner avant de le confier à Git.

## Les choix qui comptent

```yaml
# templates/deployment.yaml (l'essentiel)
spec:
  replicas: 1                          # Mémo écrit dans un fichier : un seul écrivain
  template:
    spec:
      enableServiceLinks: false        # pas de MEMO_PORT=tcp://… injecté par le Service memo
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
        fsGroup: 10001                 # le volume devient inscriptible par l'utilisateur de l'image
      containers:
        - name: memo
          image: "memo:2.0.0"
          imagePullPolicy: IfNotPresent
          readinessProbe:
            httpGet: { path: /sante, port: http }
          livenessProbe:
            httpGet: { path: /sante, port: http }
            initialDelaySeconds: 5
          resources:
            requests: { cpu: 50m, memory: 64Mi }
            limits: { memory: 128Mi }
          securityContext:
            allowPrivilegeEscalation: false
            capabilities: { drop: [ALL] }
          volumeMounts:
            - { name: donnees, mountPath: /app/data }
      volumes:
        - name: donnees
          persistentVolumeClaim: { claimName: memo-donnees }
```

- **Pas de limite CPU** : elle bride l'application même quand le nœud est libre. Une requête CPU suffit pour l'ordonnancement ; la limite **mémoire**, elle, protège les voisins.
- **Des noms fixes** (`memo`, `memo-donnees`) plutôt que `{{ .Release.Name }}` partout : au jalon suivant, Argo CD déploiera le même chart, et les ressources garderont leur nom.

## Les erreurs fréquentes

- **Mémo qui plante au démarrage** (`invalid literal for int() with base 10: 'tcp://…'`) : pour chaque Service, Kubernetes injecte des variables d'environnement dans les pods du namespace (les *service links*). Celle du Service `memo` s'appelle `MEMO_PORT`… exactement la variable de configuration de Mémo. `enableServiceLinks: false` dans la spécification du pod coupe cette injection héritée des débuts de Kubernetes (le DNS la remplace).
- **`Permission denied` sur `/app/data`** : le volume appartient à root ; sans `fsGroup: 10001`, l'utilisateur de Mémo ne peut pas écrire.
- **Deux réplicas** « pour la haute disponibilité » : deux Mémo écrivent le même fichier, et des notes disparaissent.
- **Une sonde de vie trop pressée** (sans `initialDelaySeconds`) : Kubernetes tue le conteneur avant qu'il ait fini de démarrer.
