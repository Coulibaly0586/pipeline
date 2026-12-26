## Pourquoi Helm

Déployer Mémo dans Kubernetes demande plusieurs manifestes (Deployment, Service…), presque identiques d'un environnement à l'autre : seuls le nombre de réplicas, les ressources ou une adresse changent. Copier-coller les YAML, c'est garantir qu'ils divergent.

**Helm** est le gestionnaire de paquets de Kubernetes :

| Notion | Définition |
|---|---|
| **chart** | un paquet : des **templates** de manifestes et leurs **valeurs** par défaut |
| **values** | les paramètres (`values.yaml`), surchargés par environnement (`-f values-prod.yaml`) |
| **release** | une installation d'un chart dans un cluster, avec son historique de révisions |

```
charts/memo/
├── Chart.yaml            ← nom, version du chart, version de l'application
├── values.yaml           ← les valeurs par défaut
└── templates/
    ├── deployment.yaml   ← des manifestes avec des {{ .Values.… }}
    └── service.yaml
```

Les templates utilisent la syntaxe de Go : `{{ .Values.replicaCount }}`, `{{ .Release.Name }}`, `{{ .Chart.AppVersion }}`, et des fonctions (`quote`, `toYaml`, `nindent`).

## Les commandes

| Commande | Rôle |
|---|---|
| `helm lint charts/memo` | vérifier le chart |
| `helm template memo charts/memo` | afficher les manifestes générés, sans rien installer |
| `helm install memo charts/memo -n memo --create-namespace` | installer une release |
| `helm upgrade memo charts/memo` | mettre à jour |
| `helm list -A`, `helm status memo -n memo` | voir les releases |

> 💡 `helm template` est le meilleur ami du débogage : on lit le YAML exact qui sera envoyé au cluster, avant de l'envoyer.

## Une image locale dans kind

Le cluster kind tourne dans des conteneurs : il ne voit pas les images de ta machine. `kind load docker-image` les y copie, et `imagePullPolicy: IfNotPresent` évite que Kubernetes cherche l'image sur un registre.
