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
