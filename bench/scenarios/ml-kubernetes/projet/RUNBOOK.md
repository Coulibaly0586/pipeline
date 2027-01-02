# Runbook : livrer les modèles de Kori

Git décide de ce qui tourne. On ne lance jamais `kubectl apply` sur le dossier `k8s/`.

## Livrer un modèle

1. Entraîner, et relever le numéro de version affiché sur la dernière ligne :

   ```bash
   job=$(kubectl create -f entrainement/job.yaml -o name)
   kubectl -n kori wait --for=condition=complete "$job" --timeout=10m && kubectl -n kori logs "$job" | tail -n 2
   ```

2. Comparer son AUC à celle de la version servie, dans MLflow (http://127.0.0.1:5030).
3. Mettre ce numéro dans `k8s/api.yaml` (`KORI_MODELE_VERSION`), puis commiter en disant pourquoi, et pousser.
4. Suivre le canari (environ quatre minutes) :

   ```bash
   kubectl -n argocd annotate application kori argocd.argoproj.io/refresh=normal --overwrite
   kubectl -n kori get rollout kori-api -w
   ```

## Un canari est refusé

Signes : le Rollout et l'Application sont `Degraded`. Les clients reviennent à l'ancien modèle en une trentaine de secondes : pas d'urgence.

```bash
kubectl -n kori get rollout kori-api -o jsonpath='{.status.message}'
kubectl -n kori get analysisrun --sort-by=.metadata.creationTimestamp
kubectl -n kori get analysisrun <la dernière> -o jsonpath='{.status.metricResults}'
```

À faire : `git revert` du commit de livraison, et pousser. Sans cela, Git demande toujours le mauvais modèle.

À ne pas faire : relever le seuil de l'analyse pour que le modèle passe, ou forcer la promotion.

Si la mesure est vide (`[]`), le problème vient du trafic ou de Prometheus, pas du modèle : vérifier `kubectl -n kori get pods`.

## Revenir en arrière

Le canari a réussi, mais le modèle pose problème plus tard :

```bash
git log --oneline -- k8s/api.yaml
git revert <commit de livraison>
git push
```

Le retour passe lui aussi par le canari : compter quatre minutes.

## MLflow est en panne

- Continue de marcher : les pods de l'API déjà lancés ont leur modèle en local.
- Est bloqué : tout nouveau pod (mise à l'échelle, livraison, remplacement), car l'init container ne peut pas télécharger le modèle ; et les entraînements.

```bash
kubectl -n kori get pod -l app=mlflow
kubectl -n kori get pod -l app=mlflow -o jsonpath='{.items[0].status.containerStatuses[0].lastState}'
```

`OOMKilled` : augmenter la limite de mémoire dans `k8s/mlflow.yaml`, par un commit. Ne pas livrer de modèle, ni supprimer de pod de l'API, avant son retour.
