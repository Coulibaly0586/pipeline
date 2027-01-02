## Un modèle peut réussir l'examen et rater son métier

Au cours MLOps, une barrière compare chaque candidat au champion, sur des données mises de côté. C'est indispensable, et **ça ne suffit pas**. Dans ce chapitre, tu vas entraîner un modèle « équilibré » : pendant l'entraînement, les défauts pèsent autant que les remboursements. C'est une technique courante quand une classe est rare.

| | AUC sur `evaluation.csv` | Demandes refusées (seuil 0,35) |
|---|---|---|
| version 2, normale | 0,808 | 16 % |
| version 3, équilibrée | 0,807 | **45 %** |

L'AUC mesure si le modèle **classe** bien les clients, du plus sûr au plus risqué : l'équilibrage n'y change presque rien. Mais il gonfle toutes les probabilités, et l'API compare une probabilité à un **seuil fixe**. Résultat : presque un client sur deux refusé, avec une AUC parfaite sur le papier.

## Trois façons de tester en production

| Méthode | Le nouveau modèle… | Ce qu'on apprend | Risque |
|---|---|---|---|
| **Shadow** (cours MLOps) | note tout, ne décide de rien | ses décisions, sans effet | aucun, mais double calcul |
| **Canari** | décide pour une petite part du trafic | son comportement réel, et technique | limité à cette part |
| **A/B test** | décide pour un groupe de clients fixe, pendant des semaines | son effet métier (remboursements, ventes) | assumé, mesuré statistiquement |

Un canari répond à « est-ce que ça casse ? » en quelques minutes. Il ne répond pas à « est-ce meilleur pour l'entreprise ? » : chez Kori, un défaut de paiement se voit des mois plus tard.

## Argo Rollouts

Un Deployment sait remplacer des pods, pas juger ce qu'ils font : un modèle qui répond vite et refuse tout le monde est « prêt », donc déployé partout. **Argo Rollouts** ajoute une ressource, le `Rollout`, avec des étapes :

1. `setWeight: 25` : un quart du trafic au nouveau modèle ;
2. `analysis` : interroger Prometheus, et comparer à une condition ;
3. continuer si c'est bon ; sinon **tout arrêter et revenir**, sans intervention humaine.

Sans routeur de trafic, le pourcentage vient du nombre de pods : 1 pod sur 4 reçoit environ 25 % des demandes. C'est pour cela que le HPA passe à 4 pods minimum. Pour envoyer 1 % à un canari, il faut un vrai routeur (Gateway API, Istio), qu'Argo Rollouts sait piloter.

## Que mesurer sur un canari ?

- **Technique** : erreurs, latence. Nécessaire, mais notre mauvais modèle répond vite et sans erreur.
- **Comportement du modèle** : la part de chaque décision, la distribution des scores. C'est ce qui le trahit ici, **sans attendre de connaître la vérité**.
- **Assez de trafic** : un taux sur 5 demandes ne veut rien dire. Et si la mesure n'existe pas, l'analyse doit **échouer** : pas de preuve, pas de livraison.
