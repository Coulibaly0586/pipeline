> **Prérequis** : les cours **MLOps** et **Kubernetes**. Le projet final s'appuie aussi sur **GitOps**.

## Pourquoi quitter Docker Compose ?

Dans le cours MLOps, tout Kori tenait dans un `compose.yaml`, sur une machine. C'est souvent **le bon choix** : un modèle, une équipe, un trafic modeste. Un cluster se justifie quand au moins une de ces situations arrive :

| Situation | Ce que Compose ne fait pas | Ce que Kubernetes apporte |
|---|---|---|
| La machine tombe | tout s'arrête | les pods repartent sur un autre nœud |
| Le trafic varie beaucoup | un nombre fixe de conteneurs | une mise à l'échelle automatique |
| Plusieurs équipes, plusieurs modèles | chacun son serveur | des ressources partagées, avec des quotas |
| Livrer un modèle sans risque | tout ou rien | une livraison progressive, qui s'arrête seule |
| Des entraînements lourds | ils étouffent l'API | des Jobs, sur d'autres nœuds, parfois avec GPU |

Le prix : des notions en plus, un cluster à maintenir, des pannes plus difficiles à lire. **Si aucune de ces situations n'est la tienne, garde Compose.** Savoir le dire fait partie du métier.

## Ce qui change pour un modèle

| Étape | Avec Compose | Dans le cluster |
|---|---|---|
| Registre | un service `mlflow`, un volume | un Deployment, un PersistentVolumeClaim |
| Entraîner | `docker compose run entrainement` | un **Job** |
| Réentraîner la nuit | cron ou Prefect | un **CronJob** (ou Prefect, qui sait aussi lancer des Jobs) |
| Servir | un service `api` | un Deployment, un Service, des sondes |
| Changer de modèle | déplacer l'alias `champion` | changer la **version écrite dans le manifeste** |

La dernière ligne est la plus importante du cours, on y revient au chapitre 2.

## Un entraînement est un Job

Un Deployment veut que ses pods tournent **toujours** ; un entraînement doit **se terminer**. C'est un Job :

- `restartPolicy: Never` : un échec laisse son pod, donc ses journaux, et un nouveau pod prend le relais ;
- `backoffLimit` : combien de nouveaux essais avant d'abandonner ;
- `activeDeadlineSeconds` : au-delà, on arrête tout (un entraînement bloqué coûte cher, surtout sur un GPU).

Le code **et** les données de ce cours sont dans l'image : un Job peut tomber sur n'importe quel nœud, il ne doit rien attendre de ton poste. Avec de vraies quantités de données, l'image ne contient que le code, et le Job lit un stockage objet (S3, MinIO) ou un volume.

## La mémoire, première cause de panne

Un conteneur qui dépasse sa limite de mémoire est tué net : `OOMKilled`, code 137, **sans un mot dans ses journaux**. Le machine learning y est très exposé : des données entières en mémoire, des bibliothèques lourdes. Le réflexe devant un pod qui redémarre sans raison visible :

```bash
kubectl -n kori get pod -l app=mlflow -o jsonpath='{.items[0].status.containerStatuses[0].lastState}'
```

C'est arrivé en préparant ce cours : MLflow lance par défaut des processus de travaux en arrière-plan, et dépassait 1 Gio. Sans eux, il tient dans 400 Mio.
