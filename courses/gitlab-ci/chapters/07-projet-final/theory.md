## La demande

L'équipe produit lance **stats** : Mémo observable (celui du cours Observabilité, avec ses métriques). Il lui faut un projet GitLab et un pipeline, aux mêmes exigences que Mémo, en réutilisant les modèles déjà écrits.

| Exigence | Détail |
|---|---|
| le projet | `root/stats`, privé, avec le code de `projets/obs-memo` (`memo.py`, `Dockerfile`), dans `~/memo-gitlab/stats` |
| les modèles | **inclus depuis le projet `root/memo`** (`include: project`), pas recopiés |
| quand | pipelines de merge request et de `main` seulement, sans doublon |
| vérifier | un job `verifier`, sur **tous** les pipelines : `python -m py_compile memo.py` |
| l'image | un job `image-docker`, sur `main` seulement : `localhost:5050/root/stats:<commit court>` |
| la recette | un job `deployer-recette`, sur `main` seulement : environnement **`recette-stats`**, conteneur **`stats-recette`**, à l'adresse **http://localhost:8093** |
| le changement | une modification passe par une **merge request** : son pipeline ne fait que vérifier ; la fusion livre en recette |

## Méthode

Tout a été vu : le projet et le push (chapitre 1), les règles et les merge requests (chapitre 4), l'image (chapitre 5), les modèles et les environnements (chapitre 6). La seule nouveauté est la forme `project` d'`include`, décrite dans la documentation de GitLab :

```yaml
include:
  - project: root/memo
    file: ci/modeles.yml
```
