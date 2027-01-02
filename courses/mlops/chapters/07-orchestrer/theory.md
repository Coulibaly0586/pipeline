> **Sur la carte** : les flèches entre les boîtes. Jusqu'ici, c'est toi qui lançais chaque script ; maintenant, un orchestrateur les enchaîne, à l'heure dite ou quand une alerte le demande.

## Ce que cron ne fait pas

Le cycle de vie de Kori a plusieurs rythmes :

| Quand | Quoi |
|---|---|
| chaque nuit | noter les prêts en cours (`noter_lot.py`) |
| chaque semaine | rapprocher les décisions des issues arrivées (`performance_reelle.py`) |
| si la performance alerte | valider les données, réentraîner, passer la barrière, recharger l'API |

Une ligne de cron lancerait chaque script. Mais cron ne sait pas :

- **enchaîner** des étapes qui dépendent l'une de l'autre, et s'arrêter proprement si l'une échoue ;
- **réessayer** une étape qui a échoué pour une raison passagère (MLflow qui redémarre) ;
- **garder l'historique** : qu'est-ce qui a tourné cette nuit, combien de temps, avec quelle sortie ?
- **montrer** tout cela dans une interface, et relancer un flux d'un clic ;
- **passer des paramètres** (quel lot, quelles données) sans réécrire la commande.

C'est le rôle d'un **orchestrateur**.

## Prefect

Prefect décrit les pipelines en Python pur, avec deux décorateurs :

- `@task` : une étape, avec ses reprises (`retries=2, retry_delay_seconds=5`) ;
- `@flow` : un enchaînement de tâches, et éventuellement d'autres flux (des **sous-flux**).

```python
@flow
def surveillance_hebdomadaire():
    if executer("python", "entrainement/performance_reelle.py", ...) == 0:
        return "calibration correcte"
    return reentrainement()          # un sous-flux, lancé seulement si l'alerte sort
```

Trois pièces tournent :

| Pièce | Son rôle |
|---|---|
| **le serveur Prefect** | l'API, la base de l'historique, l'interface web (port 4200) |
| **les déploiements** | un flux, ses paramètres et son planning (`cron="0 2 * * *"`) |
| **le processus qui sert les flux** (`serve`) | il interroge le serveur, et exécute les flux quand leur heure vient, ou quand on les lance à la main |

## L'automatisation garde ses garde-fous

Automatiser le réentraînement ne veut pas dire promouvoir automatiquement n'importe quoi. Le flux passe par **les mêmes étapes** qu'à la main : le schéma des données, l'entraînement, **la barrière de promotion**. Une promotion refusée n'est pas une panne : le flux se termine normalement, avec la raison du refus. Le champion ne change que si le candidat est meilleur.

C'est la différence entre le niveau 1 et le niveau 2 de maturité : au niveau 2, la machine lance le réentraînement, mais ce sont toujours les tests et la barrière qui décident.

## Les autres orchestrateurs

| Outil | Sa particularité |
|---|---|
| **Airflow** | le plus répandu en entreprise, historique (2015), des DAG en Python ; plus lourd à exploiter |
| **Dagster** | centré sur les données produites (*assets*) plutôt que sur les tâches |
| **Kubeflow Pipelines** | chaque étape est un conteneur, sur Kubernetes |
| **GitHub Actions** (`on: schedule`) | suffit pour un réentraînement hebdomadaire simple, sans interface ni reprises fines |

Les concepts se retrouvent partout : des tâches, leurs dépendances, un planning, des reprises, un historique.
