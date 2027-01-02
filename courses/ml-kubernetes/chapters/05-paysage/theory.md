## Ce que tu as construit, et ses équivalents

Tu as monté chaque pièce à la main. Des projets les fournissent toutes faites :

| Ce que tu as fait | L'équivalent « plateforme » |
|---|---|
| Init container, Deployment, Service, sondes | **KServe** : une ressource `InferenceService` |
| Job, CronJob | **Kubeflow Pipelines**, Argo Workflows ; **Kubeflow Trainer** pour l'entraînement distribué |
| Canari avec Argo Rollouts | le `canaryTrafficPercent` de KServe |
| MLflow | Kubeflow Model Registry, ou MLflow tout court |
| Un cluster, une équipe | **Kueue** : des files d'attente et des quotas entre équipes |

Les connaître permet de lire une offre d'emploi ou une architecture. Mais chacun s'installe, se met à jour et tombe en panne. L'ordre raisonnable : **commencer avec les ressources standard**, comme dans ce cours, puis adopter un outil quand la même chose se répète pour le dixième modèle.

## KServe

KServe ajoute à Kubernetes la ressource `InferenceService` : on y dit **quel modèle** et **où il est stocké**, il fabrique le reste (téléchargement par un init container, serveur adapté au format, mise à l'échelle, canari). Il connaît scikit-learn, XGBoost, MLflow, PyTorch, et les modèles de langage avec vLLM.

Le prix : un contrôleur et ses dépendances, un serveur générique (ta logique métier, comme le seuil de refus, doit aller ailleurs : un *transformer* ou un service devant), et un protocole d'appel imposé.

## Les GPU

Pour Kubernetes, un GPU est une **ressource étendue** : un nom (`nvidia.com/gpu`) et un nombre entier. Un programme installé sur chaque nœud, le *device plugin*, annonce combien il y en a ; l'ordonnanceur les compte.

- On le demande dans `limits`, et **un GPU demandé est un GPU réservé**, même inactif. C'est la première source de gaspillage.
- On ne demande pas « un demi-GPU ». Pour partager : le *time-slicing* (chacun son tour, sans isolation de mémoire), ou **MIG** (certaines cartes NVIDIA se découpent en parts isolées).
- On protège ces nœuds avec un *taint* : seuls les pods qui le tolèrent y vont, sinon une petite API occupe une machine hors de prix.
- L'allocation dynamique (**DRA**), plus récente, permet de demander un GPU par ses caractéristiques (sa mémoire, son modèle) et non par un simple compte.

**Kori a-t-elle besoin d'un GPU ?** Non. Un boosting sur quelques milliers de lignes s'entraîne en secondes sur un CPU. Les GPU servent à l'apprentissage profond et aux modèles de langage. Savoir ne pas en demander fait économiser plus que n'importe quelle optimisation.

## Et dans le cloud ?

Les services gérés (SageMaker, Vertex AI, Azure ML) proposent registre, entraînement et service sans cluster à exploiter. Ils coûtent plus cher à l'usage, et lient au fournisseur ; ils font gagner des mois à une petite équipe. Les notions restent les mêmes : version du modèle, canari, surveillance, retour arrière.
