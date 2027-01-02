## Ce que la plateforme attend

La plateforme de paiement appelle le service **avant** chaque transaction. Elle a besoin d'une réponse rapide et sans ambiguïté : `bloquer` ou `laisser`, avec le score et la version du modèle (pour enquêter plus tard). Le service ne décide pas seul : il applique le **seuil de `decision.yaml`**, calculé pour le champion. Modèle et seuil se chargent ensemble, et se rechargent ensemble.

Trois exigences d'exploitation, qui n'ont rien à voir avec le machine learning, et qui font pourtant la différence en production :

- **valider les entrées** avant le modèle : une heure à 25, un canal inconnu, un montant négatif sont refusés (422), au lieu de produire un score absurde ;
- **journaliser chaque décision** (l'entrée, le score, la décision, la version) : c'est la seule façon de mesurer la vraie performance quand les fraudes seront connues, et de répondre à un client qui demande pourquoi il a été bloqué ;
- **ne pas tourner en root** : le conteneur reçoit des données de l'extérieur, il n'a pas à avoir les pleins pouvoirs.

## Deux questions différentes : le service va-t-il bien ? Le modèle va-t-il bien ?

Prometheus répond facilement à la première : le service répond-il, en combien de temps, combien de décisions de chaque type. La seconde est plus subtile : un modèle peut répondre vite et sans erreur… et laisser passer toutes les fraudes d'une nouvelle campagne.

Sans les étiquettes (qui arrivent en retard), le meilleur signal immédiat est le **taux de blocage** : s'il double d'un coup, une attaque est en cours ou le modèle déraille ; s'il s'effondre, le modèle ne reconnaît plus rien. C'est un signal indirect, qui n'a pas besoin d'attendre les réclamations. Une alerte Prometheus le surveille en continu. La mesure directe (le rappel, avec les issues) viendra au jalon 5.
