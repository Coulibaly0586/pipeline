## La demande

Chaque équipe produit veut **son** Mémo sur le cluster, dans son namespace. Écrire une Application Argo CD à la main par équipe ne tiendra pas : demain elles seront vingt. La règle de la plateforme : **une équipe = un fichier dans Git**. Ajouter le fichier crée tout ; le retirer supprime tout. Personne ne lance `kubectl` pour une équipe.

Chaque équipe se décrit dans `equipes/<nom>.yaml`, à la racine du dépôt :

```yaml
nom: alpha
replicas: 1
nodePort: 30083
```

Pour commencer : `alpha` (1 réplica, port 30083) et `beta` (2 réplicas, port 30084).

L'outil d'Argo CD pour ça est l'**ApplicationSet** : un modèle d'Application, et un **générateur** qui fournit les valeurs. Le cours ne l'a pas montré : cherche dans la documentation d'Argo CD le **générateur Git « files »**, les **templates en Go** (`goTemplate: true`), et ce qu'il advient des ressources quand une Application générée disparaît (le *finalizer*).

> 💡 Ces ports ne sont pas reliés à ta machine (seuls 30080 à 30082 le sont, chapitre 1). Pour tester une équipe : `docker exec gitops-control-plane curl -s localhost:30083/sante`.

## Les règles du jeu

- Les vérifications regardent le **résultat** dans le cluster et dans Git.
- L'ApplicationSet est **versionné** (`argocd/memo-equipes.yaml`). C'est le seul objet que tu appliques avec `kubectl` ; ensuite, tout passe par des commits.
- Le chart du cours (`charts/memo`) est réutilisé tel quel ; staging et production ne bougent pas.

| Exigence | Chapitre |
|---|---|
| chart, valeurs | 1, 2 |
| dépôt, Application, Secret du dépôt | 3 |
| synchronisation automatique, autoréparation | 4 |
| environnements, promotion par Git | 5 |

> 💡 Pour un portfolio : montre le `git log` d'une équipe ajoutée puis retirée, à côté de l'écran d'Argo CD. C'est la démonstration la plus claire de GitOps.
