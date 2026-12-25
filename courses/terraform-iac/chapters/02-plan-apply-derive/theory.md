## Lire un plan

| Symbole | Action |
|---|---|
| `+` | créer |
| `~` | modifier sur place |
| `-/+` | **remplacer** : détruire puis recréer (un attribut ne peut pas changer à chaud) |
| `-` | détruire |

> ⚠️ Un `-/+` sur une base de données, c'est la perte de ses données. On lit **toujours** le plan, et on cherche les remplacements avant de taper `yes`.

## La dérive

Quelqu'un supprime ou modifie une ressource **à la main**, hors de Terraform : l'infrastructure réelle ne correspond plus au code. C'est la **dérive** (*drift*). Le prochain `plan` la détecte (il compare le code, le state et la réalité), et `apply` remet l'infrastructure en conformité avec le code.

`terraform plan -detailed-exitcode` renvoie :

| Code | Sens |
|---|---|
| 0 | aucun changement : la réalité correspond au code |
| 1 | erreur |
| 2 | des changements sont nécessaires (dérive, ou code modifié) |

Une tâche planifiée qui lance ce plan chaque nuit et alerte sur le code 2, c'est une **détection de dérive** automatique.

## Construire une image avec Terraform

La ressource `docker_image` peut construire l'image depuis un dossier (`build { context = … }`). L'argument `triggers` force une reconstruction quand le code change (ici, l'empreinte de `memo.py`).

`upload` dépose un fichier dans le conteneur : la configuration de nginx, écrite à côté du code Terraform.
