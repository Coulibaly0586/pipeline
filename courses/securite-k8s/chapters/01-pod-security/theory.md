## Ce qu'un conteneur peut faire par défaut

Sans précaution, un conteneur tourne souvent en **root**, garde des **capacités Linux** (changer les permissions, ouvrir des ports bas, tracer d'autres processus), peut écrire partout dans son système de fichiers, et un pod peut même demander le mode **privileged** : l'accès complet au nœud. Une faille dans l'application devient alors une faille du cluster.

## Les Pod Security Standards

Kubernetes définit trois niveaux, du plus permissif au plus strict :

| Niveau | Pour qui | Ce qu'il interdit |
|---|---|---|
| **privileged** | composants système (CNI, stockage) | rien |
| **baseline** | la plupart des applications | privileged, partage du réseau ou des processus de l'hôte, capacités dangereuses |
| **restricted** | les applications, en production | en plus : root, élévation de privilèges, capacités (toutes retirées), seccomp absent |

**Pod Security Admission**, intégré à Kubernetes, applique un niveau par **namespace**, avec trois modes, combinables :

```yaml
metadata:
  labels:
    pod-security.kubernetes.io/enforce: restricted   # refuse les pods non conformes
    pod-security.kubernetes.io/warn: restricted      # avertit kubectl
    pod-security.kubernetes.io/audit: restricted     # note dans les journaux d'audit
```

## Un conteneur conforme à restricted

```yaml
securityContext:
  runAsNonRoot: true
  allowPrivilegeEscalation: false
  capabilities:
    drop: ["ALL"]
  seccompProfile:
    type: RuntimeDefault       # filtre les appels système dangereux
  readOnlyRootFilesystem: true # (pas exigé par restricted, mais recommandé)
```

Avec `readOnlyRootFilesystem`, l'application n'écrit que dans des volumes déclarés (`emptyDir`, volume persistant) : un attaquant ne peut pas déposer d'outil dans le conteneur.

> 💡 `kubectl apply --dry-run=server` envoie le manifeste à l'API, qui le valide (admission comprise) **sans rien créer** : le moyen le plus sûr de tester une règle de sécurité.
