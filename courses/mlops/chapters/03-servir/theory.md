> **Sur la carte** : le service. Le champion du registre répond aux agences, en ligne et par lots, et chaque décision est journalisée.

## Servir un modèle

Un modèle dans le registre ne sert à personne tant qu'aucune application ne peut l'interroger. Deux façons de l'utiliser :

| Mode | Quand | Exemple chez Kori |
|---|---|---|
| **en ligne** (*online*) | une réponse tout de suite, une demande à la fois | l'agent d'agence saisit une demande de prêt, l'API répond en 100 ms |
| **par lots** (*batch*) | beaucoup de prédictions, pas d'urgence | noter chaque nuit tous les prêts en cours |

Le chapitre fait les deux : une **API HTTP** avec FastAPI (l'application des agences envoie une demande en JSON et reçoit une probabilité de défaut et une décision), puis un script qui note un lot entier d'un coup. Les deux lisent **le même champion** : un client ne doit pas recevoir deux risques différents selon l'heure de la journée.

Il existe un troisième mode, **en flux** (*streaming*) : le modèle note des événements au fil de l'eau, lus dans une file comme Kafka. Par exemple, chaque transaction de mobile money pour repérer une fraude. C'est un mode en ligne sans requête HTTP, pour de très gros débits.

## Le champion, pas un numéro

Au démarrage, l'API demande au registre quelle version porte l'alias `champion`, et la charge :

```python
version = mlflow.MlflowClient().get_model_version_by_alias("risque-credit", "champion").version
modele = mlflow.sklearn.load_model(f"models:/risque-credit/{version}")
```

Elle garde le numéro pour l'afficher dans `/sante` et dans chaque réponse : quand une décision est contestée, on sait quel modèle l'a prise.

Une route `/recharger` relit l'alias **sans redémarrer** : après une promotion ou un retour arrière, l'API sert le nouveau champion en une seconde.

## Valider les entrées

Un modèle accepte n'importe quel nombre : un âge de 12 ans ou un revenu négatif donnent une probabilité, fausse, **sans erreur**. C'est pire qu'un plantage. L'API refuse donc les entrées absurdes **avant** le modèle, avec Pydantic :

```python
class Demande(BaseModel):
    age: int = Field(ge=18, le=75)
    secteur_activite: Literal["Commerce", "Agriculture", ...]
    revenu_mensuel_fcfa: int = Field(gt=0)
```

Une demande invalide reçoit un **422** qui dit quel champ pose problème.

## Les mêmes versions partout

Le modèle a été enregistré avec scikit-learn 1.10.0. S'il est chargé avec une autre version, au mieux un avertissement, au pire des prédictions différentes sans aucun message. L'image de l'API fige donc **les mêmes versions** que l'image d'entraînement pour scikit-learn, pandas et skops. MLflow note d'ailleurs ces versions dans le modèle (`requirements.txt` à côté du fichier du modèle, dans les artefacts du run).

## Journaliser les prédictions

Chaque prédiction est écrite dans un journal, une ligne JSON par demande : l'heure, l'entrée, la probabilité, la décision, la version du modèle.

```json
{"horodatage": "2027-01-04T09:12:44+00:00", "id_pret": "LN00001", "entree": {"age": 34, ...}, "probabilite_defaut": 0.211, "decision": "accord", "version": 2}
```

Ce journal sert trois fois :

- **expliquer** une décision contestée (quelle entrée, quel modèle) ;
- **surveiller** la dérive : ce que le modèle voit aujourd'hui ressemble-t-il à ce qu'il a appris ? (chapitre 5) ;
- **réentraîner** : une fois l'issue des prêts connue, ces demandes deviennent de nouvelles données d'entraînement. Le numéro du prêt (`id_pret`) sert à ce rapprochement : il est journalisé, mais ce n'est pas une entrée du modèle.

> Un vrai journal de production contient des données personnelles : il se protège (accès, durée de conservation) comme une base de clients.

## Survivre à une panne du registre

L'API dépend de MLflow pour **démarrer**. Si MLflow est en panne au moment d'un redémarrage (une mise à jour, un serveur qui redémarre la nuit), l'API ne démarre plus, et la panne d'un outil interne devient une panne pour les agences.

La parade : une **copie locale** du dernier champion chargé. L'API la met à jour à chaque chargement, et repart dessus si MLflow ne répond pas. Elle le dit dans `/sante` (`"source": "copie locale"`), pour que l'astreinte sache qu'elle tourne en mode dégradé.

Deux réglages rendent la panne rapide à constater : par défaut, le client MLflow réessaie pendant plusieurs minutes avant d'abandonner. `MLFLOW_HTTP_REQUEST_MAX_RETRIES` et `MLFLOW_HTTP_REQUEST_TIMEOUT` réduisent cette attente à quelques secondes.

## Le seuil de décision

Le modèle donne une probabilité. La **décision** (accord ou refus) vient d'un seuil choisi par le métier, pas par le modèle : ici 0,35, lu dans `KORI_SEUIL_REFUS`. Un seuil plus bas refuse plus de prêts risqués, mais aussi plus de bons clients. C'est un choix de la direction des risques, qui doit pouvoir le changer sans réentraîner.

Comment le choisir ? D'après le coût des deux erreurs : un défaut manqué (l'argent prêté, perdu) et un bon client refusé (les intérêts perdus, et un client parti). Le cours *Les fondamentaux du machine learning* le calcule sur un autre modèle et arrive à 0,30 ; ici, la direction de Kori a retenu 0,35. Le chiffre compte moins que la règle : le seuil vient du métier, se documente dans la fiche du modèle, et se recalcule quand les coûts changent.
