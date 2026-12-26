## La demande

Les équipes produit veulent chacune **leur Mémo de recette**, pour tester avant la production, sans toucher à l'environnement que tu as construit pendant le cours. Aujourd'hui, deux équipes : `alpha` et `beta`. Demain, il y en aura d'autres : ajouter une équipe doit se faire **en changeant une variable**, rien d'autre.

| | La production (le cours) | La recette |
|---|---|---|
| dossier | `~/memo-infra` | `~/memo-infra/recette` |
| state | base `tfstate`, schéma par défaut | même base, schéma **`recette`** |
| Mémo | un conteneur `memo` | un conteneur **par équipe** : `memo-recette-alpha`, `memo-recette-beta` |
| volume | `memo-donnees` | un **par équipe** |
| nginx | port 8090 | port **8091**, une route par équipe : `/alpha/`, `/beta/` |

Réutilise ce qui existe : le module `../modules/service`, le code de Mémo dans `../app`, la base `tfstate` et `backend.env` du chapitre 4.

## Les règles du jeu

- Aucune commande n'est donnée : tout a été vu dans les chapitres 1 à 6, sauf deux outils de Terraform, à chercher dans la documentation : **`for_each` sur un module**, et la fonction **`templatefile`**.
- Les vérifications regardent le **résultat** (state, conteneurs, réponses HTTP) et la qualité du code.
- La production ne doit pas bouger : son `terraform plan` doit rester sans aucun écart.

| Exigence | Chapitre |
|---|---|
| ressources Docker, image, réseau | 1, 2 |
| variables typées, validation, outputs | 3 |
| backend pg, aucun identifiant dans le code | 4 |
| module | 5 |
| TFLint, format | 6 |

> 💡 Pour un portfolio : un README qui montre le plan d'ajout d'une troisième équipe (`terraform plan -var 'equipes=["alpha","beta","gamma"]'`) prouve mieux qu'un long discours que ton code est réutilisable.
