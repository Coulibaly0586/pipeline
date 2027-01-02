## Qui décide du modèle en production ?

Dans le cours MLOps, l'API chargeait l'alias `champion` du registre : déplacer l'alias changeait le modèle. Dans un cluster, cette méthode pose trois problèmes :

- deux pods démarrés à cinq minutes d'écart peuvent servir **deux modèles différents**, sans que personne ne l'ait voulu ;
- `kubectl rollout undo` ramène les anciens pods… qui chargent le même alias, donc **le même mauvais modèle** ;
- une livraison progressive a besoin de **deux versions en même temps**, chacune identifiée.

Ici, la version est donc **écrite dans le manifeste** (`KORI_MODELE_VERSION`). Changer de modèle, c'est changer le manifeste : Kubernetes y voit une nouvelle version de l'application, la déploie progressivement, et sait revenir en arrière. Le registre garde son rôle (d'où vient le modèle, que vaut-il) ; l'alias `champion` peut y rester, comme une information.

## Un init container pour le modèle

Où mettre le fichier du modèle ?

| Choix | Pour | Contre |
|---|---|---|
| Dans l'image de l'API | un seul objet à livrer, aucune dépendance au démarrage | une image à reconstruire à chaque modèle ; lourde si le modèle l'est |
| Téléchargé par l'API au démarrage | une image pour tous les modèles | l'API doit connaître le registre, et mêle deux métiers |
| **Téléchargé par un init container** | une image pour tous les modèles, une API qui ne lit qu'un dossier | le registre doit répondre quand un pod **démarre** |

Un **init container** s'exécute avant le conteneur principal, et doit réussir. Ici, il copie le modèle du registre vers un volume partagé (`emptyDir`), que l'API lit en lecture seule. C'est aussi la méthode de KServe (chapitre 5).

Sa limite, à connaître : si MLflow est en panne, les pods déjà lancés continuent, mais aucun nouveau ne démarre. Un registre de modèles est une brique de production.

## Trois sondes, trois conséquences

| Sonde | Question | Si elle échoue |
|---|---|---|
| `startupProbe` | a-t-il fini de démarrer ? | on attend, puis on redémarre le conteneur |
| `readinessProbe` | peut-il recevoir du trafic ? | retiré du Service, **pas redémarré** |
| `livenessProbe` | est-il bloqué ? | **redémarré** |

Charger un modèle prend du temps : sans `startupProbe`, la sonde de vie tuerait un pod qui démarre normalement. Et la sonde de vie (`/sante`) ne doit **jamais** dépendre d'un service extérieur : une panne de MLflow redémarrerait alors toutes les API, et transformerait un incident mineur en coupure totale.

## Remplacer sans couper

Quand un pod s'arrête, deux choses partent **en même temps** : le signal d'arrêt au conteneur, et son retrait du Service. Pendant une seconde ou deux, du trafic arrive encore vers un pod qui s'éteint. Trois réglages l'évitent :

- `maxUnavailable: 0` : on ajoute un pod prêt avant d'en retirer un ;
- `preStop: sleep 5` : le pod continue de servir cinq secondes, le temps que tout le monde l'oublie ;
- un **PodDisruptionBudget** : lors d'une maintenance (un nœud vidé), Kubernetes refuse de descendre sous un minimum de pods.
