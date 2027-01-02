> **Sur la carte** : le suivi et le registre. Chaque entraînement laisse une trace, et le modèle de production se désigne par un alias.

## Le cahier de laboratoire

Une data scientist essaie des dizaines de modèles : d'autres algorithmes, d'autres paramètres, d'autres données. Trois semaines plus tard, la question tombe : « le modèle en production, c'était lequel, et pourquoi lui ? ». Sans trace, personne ne sait répondre.

**MLflow** est le cahier de laboratoire du machine learning, et un outil libre très répandu. Il joue deux rôles :

| Rôle | Ce qu'il garde |
|---|---|
| **suivi des expériences** (*tracking*) | chaque entraînement (un *run*) : ses paramètres, ses métriques, ses étiquettes, ses fichiers |
| **registre de modèles** (*model registry*) | les modèles retenus, numérotés (version 1, 2, 3…), avec des **alias** comme `champion` |

## Le serveur

Le serveur MLflow garde deux choses :

- les **métadonnées** (runs, paramètres, métriques, registre) dans une base : SQLite ici, PostgreSQL pour une équipe ;
- les **artefacts** (les fichiers des modèles) dans un dossier, ou un stockage objet comme S3.

```text
mlflow server --backend-store-uri sqlite:////mlflow/mlflow.db --artifacts-destination /mlflow/artefacts
```

Les deux vivent dans un **volume** : supprimer le conteneur ne doit pas effacer l'historique. Les clients n'écrivent jamais directement dans ce dossier : ils envoient les fichiers au serveur, qui les range (on dit qu'il **sert les artefacts**).

`--allowed-hosts` liste les noms sous lesquels le serveur accepte d'être appelé : `mlflow:5000` depuis les autres conteneurs, `127.0.0.1:5010` depuis ta machine. C'est une protection contre les attaques de type *DNS rebinding*, qui passent par un navigateur.

Le serveur ne demande aucun mot de passe : il reste sur `127.0.0.1`. Pour l'interface web depuis ton poste, passe par un tunnel SSH :

```bash
ssh -L 5010:127.0.0.1:5010 ubuntu@<ta-vm>     # puis http://127.0.0.1:5010 dans ton navigateur
```

## Sécuriser le registre en équipe

Sur ta VM, `127.0.0.1` suffit. Dans une équipe, le registre devient un point sensible : qui peut déplacer l'alias `champion` décide de ce qui tourne en production. Quatre mesures :

- **l'authentification** : MLflow a un mode avec comptes et permissions (`mlflow server --app-name basic-auth`), ou on le place derrière un proxy (nginx, un SSO) qui exige une connexion ;
- **le chiffrement** : HTTPS entre les clients et le serveur, comme pour toute API ;
- **le moindre privilège** : la CI a un compte qui peut enregistrer des modèles et déplacer les alias ; l'API, un compte en lecture seule ; les data scientists, un accès à leurs expériences. Les identifiants vont dans les secrets de la CI, jamais dans le code ;
- **la base et les artefacts** : PostgreSQL et un stockage objet (S3, MinIO) sauvegardés, car le registre est la mémoire de tous les modèles passés.

## Enregistrer un entraînement

Le client lit l'adresse du serveur dans `MLFLOW_TRACKING_URI` :

```python
mlflow.set_experiment("risque-credit")                    # un classeur d'essais
with mlflow.start_run(run_name="boosting-42"):
    mlflow.log_params({"algo": "boosting", "graine": 42})
    mlflow.log_metric("auc_validation", 0.7948)
    mlflow.set_tag("donnees_sha256", "95132976…")         # l'empreinte du chapitre 1
    mlflow.sklearn.log_model(pipeline, name="modele", registered_model_name="risque-credit")
```

`registered_model_name` fait deux choses à la fois : il range le modèle dans le run, et crée une **nouvelle version** dans le registre.

## skops plutôt que pickle

Un fichier **pickle** peut contenir du code, exécuté **au chargement**. Charger un modèle pickle venu d'ailleurs, c'est comme exécuter un script inconnu. MLflow 3 enregistre donc les modèles scikit-learn avec **skops**, un format qui ne contient que des données et refuse les types qu'il ne connaît pas.

Les arbres de décision (donc le *gradient boosting*) utilisent un type que skops refuse par défaut, parce qu'un fichier piégé pourrait faire lire la mémoire hors limites. On le déclare **de confiance**, explicitement et lui seul, parce que c'est nous qui produisons ces fichiers :

```python
mlflow.sklearn.log_model(..., skops_trusted_types=["sklearn.tree._tree.Tree"])
```

## Champion : un alias, pas un numéro

Le registre numérote les versions. La production ne doit pas coder « version 2 » en dur : elle demande **le champion**.

```python
client = mlflow.MlflowClient()
client.set_registered_model_alias("risque-credit", "champion", "2")
mlflow.sklearn.load_model("models:/risque-credit@champion")     # la version que pointe l'alias
```

Changer de modèle en production revient alors à **déplacer l'alias**, sans toucher au code ni reconstruire d'image. Et revenir en arrière aussi.

## Comparer honnêtement

L'AUC de validation de deux runs ne se compare que s'ils ont été entraînés **sur les mêmes données**, avec le même découpage. Ici, même fichier et même graine : la comparaison tient. Au chapitre 4, la promotion automatique ira plus loin : elle évaluera le candidat et le champion sur un même jeu mis de côté.
