## La mise à jour progressive

Changer l'image d'un Deployment crée un **nouveau ReplicaSet**. Avec la stratégie `RollingUpdate`, Kubernetes remplace les pods **petit à petit**, en attendant que chaque nouveau pod soit **prêt** (readinessProbe) avant de retirer un ancien : aucune coupure.

```yaml
strategy:
  rollingUpdate:
    maxSurge: 1          # pods en plus pendant la mise à jour
    maxUnavailable: 0    # aucun pod en moins
```

(Mémo, avec son volume RWO, utilise `Recreate` depuis le chapitre 5 : une courte coupure, mais pas de conflit sur le disque.)

## L'historique

Chaque changement du modèle de pod crée une **révision**. L'ancien ReplicaSet est conservé (à 0 pod) : c'est ce qui permet le retour arrière.

```bash
kubectl rollout status deployment/memo     # attendre la fin
kubectl rollout history deployment/memo    # les révisions
kubectl rollout undo deployment/memo       # revenir à la précédente
kubectl rollout undo deployment/memo --to-revision=2
```

L'annotation `kubernetes.io/change-cause` remplit la colonne CHANGE-CAUSE de l'historique : un journal des déploiements.

## Une mise à jour qui échoue

Une image introuvable (`ImagePullBackOff`) ou une sonde qui ne passe jamais : le nouveau pod n'est jamais prêt. Avec `RollingUpdate`, les anciens pods continuent de servir ; avec `Recreate`, le service est coupé. Dans les deux cas, `rollout undo` répare en une commande.

> 💡 `progressDeadlineSeconds` (10 minutes par défaut) marque la mise à jour en échec si elle ne progresse plus : c'est ce que surveillent les outils de déploiement.
