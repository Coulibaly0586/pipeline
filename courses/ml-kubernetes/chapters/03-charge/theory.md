## Comment l'autoscaler calcule

Le **HorizontalPodAutoscaler** (HPA) relève régulièrement une mesure (toutes les 15 secondes par défaut) et applique une règle de trois :

```text
pods voulus = pods actuels × (valeur mesurée / valeur visée), arrondi au-dessus
```

Avec 2 pods à 210 % d'utilisation et une cible de 70 % : 2 × 210 / 70 = 6 pods, dans la limite de `maxReplicas`.

L'« utilisation » est un pourcentage de la **demande** de CPU (`requests`), pas du nœud. Deux conséquences :

- sans `requests.cpu`, le HPA sur le CPU ne peut rien calculer ;
- une demande trop basse fait grimper le pourcentage, et multiplie les pods pour rien.

Les mesures viennent de **metrics-server**, que kind n'installe pas.

## Monter vite, descendre lentement

Monter trop tard coûte des clients ; descendre trop tôt oblige à remonter aussitôt. Le HPA attend donc par défaut **cinq minutes** avant de réduire (`stabilizationWindowSeconds: 300`). On le réduit ici à une minute, pour voir la descente sans patienter.

## Le CPU, et le reste

| Signal | Bon pour | Limite |
|---|---|---|
| **CPU** | un modèle classique (scikit-learn, XGBoost) : chaque prédiction consomme du CPU | aveugle si le modèle calcule sur GPU |
| **Demandes par seconde, par pod** | un trafic de demandes semblables | il faut exposer la métrique au HPA (KEDA, adaptateur Prometheus) |
| **Longueur d'une file** | des traitements par lots | idem ; KEDA sait descendre jusqu'à zéro |
| **Latence** | ce que ressent le client | piège : si la lenteur vient d'une base en aval, ajouter des pods l'aggrave |

## Ce que la mise à l'échelle ne résout pas

- **Le démarrage** : un pod met le temps de télécharger et de charger son modèle avant d'aider. Quelques secondes pour Kori, plusieurs minutes pour un modèle de langage. On garde une marge (`minReplicas`, une cible à 70 % et pas 95 %).
- **Les nœuds** : le HPA ajoute des pods, pas des machines. Quand le cluster est plein, ils restent `Pending` ; c'est le rôle d'un autoscaler de nœuds (Cluster Autoscaler, Karpenter).
- **La facture** : `maxReplicas` est aussi un plafond de dépense.
