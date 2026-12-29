## La démarche

D'abord geler, exporter, importer, vérifier : aucune note ne peut se perdre entre l'export et l'import. Puis, pour l'urgence, **deux commits** : le réglage qui empêche la coupure, ensuite la nouvelle version, mesurée.

## La migration

```bash
docker compose -f ancien/compose.yaml stop memo
docker compose -f ancien/compose.yaml cp memo:/app/data/notes.json livrables/notes-export.json
pod=$(kubectl --context kind-noteo -n noteo get pod -l app.kubernetes.io/name=memo -o jsonpath='{.items[0].metadata.name}')
kubectl --context kind-noteo cp livrables/notes-export.json noteo/$pod:/app/data/notes.json -c memo
```

L'ancien conteneur et son volume restent là : tant que la bascule n'est pas confirmée, c'est le retour arrière.

## L'urgence, en deux temps

**Premier commit**, sans changer la version : la stratégie et le délai de grâce.

```yaml
spec:
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 0
      maxSurge: 1
  template:
    spec:
      containers:
        - name: memo
          lifecycle:
            preStop:
              exec:
                command: ["sleep", "5"]
```

**Second commit** : `MEMO_VERSION` à 2.1.0, avec la mesure qui tourne pendant le déploiement. Le pod qui s'arrête a maintenant son `preStop` : il répond encore pendant les quelques secondes où le Service l'oublie.

## Pourquoi deux commits ?

Kubernetes arrête l'**ancien** pod avec l'**ancien** manifeste. Si le `preStop` arrive avec la 2.1.0, le pod 2.0.0 qui s'arrête n'en a pas : il coupe ses connexions aussitôt, et la mesure compte quelques erreurs. C'est l'erreur la plus fréquente de ce jalon, et elle ne se voit qu'avec une mesure.

## Les erreurs fréquentes

- **Importer avant d'arrêter l'ancien** : une note écrite entre-temps est perdue.
- **`kubectl edit` en urgence** : Argo CD (selfHeal) remet aussitôt l'ancienne valeur. Tout passe par Git, même pressé.
- **Une mesure lancée après le push** : elle ne couvre pas le moment où les pods changent, et « zéro erreur » ne prouve rien.
