## Le MLOps, c'est quoi ?

Une data scientist entraîne un modèle dans un notebook. Il prédit bien. Et ensuite ? Pour que les agences de Kori Microfinance s'en servent chaque jour, il faut répondre à des questions qu'aucun notebook ne pose :

- quel modèle tourne en production, entraîné sur quelles données, avec quel code ?
- peut-on le ré-entraîner demain et obtenir **le même** modèle ?
- qui empêche un modèle moins bon de remplacer le bon ?
- comment sait-on qu'il se trompe davantage depuis trois semaines ?

Le **MLOps** applique au machine learning ce que le DevOps applique au logiciel : versionner, tester, automatiser, déployer, surveiller. Avec une difficulté en plus : le comportement d'un modèle ne dépend pas que de son code, mais aussi de **ses données**. Un logiciel inchangé fait la même chose dans un an ; un modèle inchangé, lui, se dégrade quand le monde qu'il observe change.

| Le DevOps versionne | Le MLOps versionne en plus |
|---|---|
| le code | les données d'entraînement |
| les dépendances | les paramètres et les métriques de chaque essai |
| l'image déployée | le modèle entraîné (un fichier, produit par le code **et** les données) |

## La carte du système

Voici ce que tu vas construire, pièce par pièce, au fil du cours. Chaque chapitre commence par situer sa pièce sur cette carte.

```text
           ┌──────────────┐   ┌───────────────────┐    ┌────────────────────────┐
 données ─▶│ entraînement │──▶│ suivi et registre │──▶ │ barrière de promotion  │
 (SHA-256) │ reproductible│   │ (MLflow)          │    │ (tests, AUC, segments) │
           └──────────────┘   └───────────────────┘    └───────────┬────────────┘
                 ▲ ch. 1               ▲ ch. 2                     │ alias champion (ch. 4)
                 │                                                 ▼
  ┌──────────────┴──────────┐   ┌──────────────────────┐   ┌───────────────────┐
  │ réentraînement          │◀──│ surveillance         │◀──│ service           │◀── demandes
  │ et retour arrière (ch.6)│   │ métriques, dérive,   │   │ API et lots (ch.3)│    des agences
  └─────────────────────────┘   │ performance (ch. 5)  │   │ + journal         │
                                └──────────────────────┘   └───────────────────┘
```

Les chapitres 6 et 7 ajoutent deux pièces transversales : le **versionnage des données** (DVC, à gauche de la carte) et un **orchestrateur** (Prefect) qui enchaîne les flèches tout seul.

Deux boucles se croisent : celle du **code** (un changement passe les tests, puis la CI) et celle des **données** (les clients changent, la surveillance le voit, on réentraîne). Le DevOps n'a que la première.

## D'où vient le MLOps

| Année | Étape |
|---|---|
| 2015 | Des ingénieurs de Google publient *Hidden Technical Debt in Machine Learning Systems* : dans un système de ML réel, le code du modèle n'est qu'une petite boîte au milieu de la collecte des données, de la configuration, du service et de la surveillance. Le reste coûte le plus cher. |
| 2017 | Uber décrit Michelangelo, sa plateforme interne qui entraîne, déploie et surveille des milliers de modèles. Les grandes entreprises construisent chacune la leur. |
| 2018 | MLflow (Databricks) et Kubeflow (Google) sortent en logiciel libre : les briques deviennent accessibles à tous. Le mot **MLOps** se répand. |
| 2020 | Google publie ses « niveaux de maturité » du MLOps (ci-dessous). Les clouds proposent leurs plateformes : SageMaker, Vertex AI, Azure ML. |
| 2023 | Les grands modèles de langage arrivent en production : le **LLMOps** reprend les mêmes idées (versionner, évaluer, surveiller) pour les prompts et les LLM. |

## Les niveaux de maturité

| Niveau | Comment on travaille | Chez Kori |
|---|---|---|
| **0 : manuel** | un notebook, un modèle copié à la main sur un serveur, réentraîné quand quelqu'un y pense | le point de départ, le notebook d'Aïcha |
| **1 : pipeline automatisé** | l'entraînement est un script reproductible, les modèles sont suivis et promus automatiquement, la production est surveillée, le réentraînement est un geste simple et sûr | ce que tu auras à la fin du cours |
| **2 : CI/CD du pipeline** | le pipeline lui-même est testé et déployé par la CI, le réentraînement se déclenche seul (par calendrier ou par alerte), de nombreux modèles tournent en parallèle | les chapitres 6 et 7 (données versionnées, orchestration) vont dans ce sens |

La plupart des équipes ont intérêt à atteindre **solidement le niveau 1** avant de viser le 2. Un niveau 2 bâti sur des données non versionnées et sans surveillance automatise surtout les erreurs.

## Les métiers

| Métier | Son travail | Son livrable |
|---|---|---|
| **data scientist** | explorer les données, choisir et évaluer un modèle | un notebook, une analyse, un modèle candidat |
| **ML engineer** | transformer ce travail en code de production : pipeline d'entraînement, service | le script, l'API |
| **ingénieur MLOps** | la plateforme et les garde-fous : suivi, registre, CI, déploiement, surveillance, réentraînement | l'outillage, les barrières, les alertes, les runbooks |
| **data engineer** | amener des données fiables jusqu'au modèle | les flux et les tables de données |

Dans une petite équipe, une seule personne tient souvent plusieurs rôles. Ce cours te met dans ceux de ML engineer et d'ingénieur MLOps.

## Les outils du marché

Le cours utilise des outils libres, qui tournent sur ta machine. Les concepts se transposent directement :

| Besoin | Dans le cours | Autres choix courants |
|---|---|---|
| suivi des expériences, registre | MLflow | Weights & Biases, Neptune, les registres des clouds |
| service du modèle | FastAPI + Docker | BentoML, KServe, Seldon, les points de terminaison des clouds |
| versionner les données | empreinte SHA-256, puis DVC (ch. 6) | lakeFS, Delta Lake |
| valider les données | tests pytest, puis pandera (ch. 6) | Great Expectations, Soda |
| orchestrer | `ci.sh`, GitHub Actions, puis Prefect (ch. 7) | Airflow, Dagster, Kubeflow Pipelines |
| surveiller | Prometheus, PSI maison | Evidently, WhyLabs, Arize |
| plateforme tout-en-un | | SageMaker (AWS), Vertex AI (Google), Azure ML, Databricks |

Un ingénieur MLOps ne connaît pas tous les outils : il sait **quel problème** chacun résout, et le reconnaît sous un autre nom.

> **Sur la carte** : l'entraînement reproductible, la première pièce. Tout le reste en dépend : on ne peut ni comparer, ni promouvoir, ni réentraîner un modèle qu'on ne sait pas refaire.

## Pourquoi le notebook ne suffit pas

Ouvre `notebook_aicha.py` : c'est l'export du notebook d'Aïcha. Il marche, et pourtant :

- **il n'est pas reproductible** : `train_test_split` et `RandomForestClassifier` tirent au hasard sans graine. Deux exécutions, deux modèles, deux AUC.
- **les cellules ont été lancées dans le désordre** : la cellule 3 a disparu, la cellule 7 a été relancée avec d'autres paramètres. L'état de la mémoire du notebook ne correspond à aucun ordre du fichier.
- **l'environnement n'est écrit nulle part** : quelle version de scikit-learn ? Un modèle enregistré avec une version peut refuser de se charger avec une autre.
- **on ne sait pas sur quelles données** : `prets.csv` de quel jour ?
- **la préparation est hors du modèle** : `get_dummies` transforme les données avant l'entraînement. En production, il faudra refaire **exactement** la même transformation, sinon le modèle reçoit des colonnes dans un autre ordre.

Le notebook reste l'outil idéal pour **explorer**. Pour produire, on écrit un **script**.

## Figer l'environnement

Un modèle dépend des versions exactes des bibliothèques. On les fige dans `requirements.txt`, et on construit une **image Docker** d'entraînement : la même sur ta machine, dans la CI et sur un serveur.

```text
scikit-learn==1.10.0
pandas==3.1.2
```

Le code et les données ne sont pas copiés dans l'image : on les **monte** (`-v "$PWD:/travail"`). L'image est l'environnement, le dépôt Git contient le code.

## Identifier les données

Un nom de fichier ne dit rien du contenu. Une **empreinte SHA-256** si : le moindre octet changé donne une empreinte complètement différente.

```bash
sha256sum donnees/*.csv > donnees/SHA256SUMS     # noter les empreintes
sha256sum -c donnees/SHA256SUMS                  # vérifier que rien n'a changé
```

Le script d'entraînement écrira l'empreinte des données dans ses métriques : on saura toujours sur quelles données un modèle a été entraîné. (Pour de gros volumes, des outils comme DVC versionnent les données à côté de Git sur le même principe.)

## Un entraînement reproductible

Trois règles :

1. **Une graine** (`random_state`) partout où le hasard intervient : le découpage entraînement / validation, et le modèle.
2. **La préparation dans le modèle** : un `Pipeline` scikit-learn enchaîne la préparation (mise à l'échelle, encodage des catégories) et le modèle. Le fichier enregistré contient les deux ; la production n'a rien à refaire.
3. **Les paramètres en arguments** (`--algo`, `--graine`, `--donnees`), pas modifiés à la main dans le code.

```python
pipeline = Pipeline([
    ("preparation", ColumnTransformer([
        ("numeriques", StandardScaler(), NUMERIQUES),
        ("categorielles", OneHotEncoder(handle_unknown="ignore"), CATEGORIELLES),
    ])),
    ("modele", GradientBoostingClassifier(random_state=graine)),
])
```

`handle_unknown="ignore"` : une ville jamais vue à l'entraînement ne fait pas planter la prédiction.

## L'AUC, en deux phrases

Le modèle donne une **probabilité de défaut**. L'**AUC** mesure s'il classe bien les emprunteurs : c'est la probabilité qu'un prêt non remboursé reçoive une note plus élevée qu'un prêt remboursé. 0,5 : le hasard. 1 : parfait. Autour de 0,8 : un modèle utile pour ce genre de données.
