## Ne pas se répéter

Le pipeline de Mémo répète la même image, le même cache, la même connexion au registre, la même règle « seulement sur main ». GitLab offre trois outils :

| Outil | Rôle |
|---|---|
| **job caché** : un nom qui commence par un point (`.python`) | un modèle : jamais exécuté, seulement réutilisé |
| `extends: .python` (ou une liste) | le job hérite du modèle, et peut en redéfinir une partie |
| `include:` | importe d'autres fichiers : du même dépôt (`local`), d'un autre projet (`project`), ou un modèle fourni par GitLab (`template`) |

```yaml
# ci/modeles.yml
.sur-main:
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH

# .gitlab-ci.yml
include:
  - local: ci/modeles.yml

paquet:
  extends: .sur-main
```

Avec `include: project`, une équipe plateforme publie **un** fichier de modèles que tous les projets réutilisent : une correction (une version d'image, une option de sécurité) profite à tous d'un coup. C'est ce que fera le projet final.

## Les environnements

Un job qui déploie déclare son **environnement** :

```yaml
deployer-recette:
  environment:
    name: recette
    url: http://localhost:8091
```

GitLab garde alors, pour chaque environnement, l'**historique des déploiements** : quel commit, quel pipeline, qui, quand. **Operate → Environments** répond à la question qu'on pose en pleine panne : « qu'est-ce qui tourne en production, et depuis quand ? ». Le bouton **Re-deploy** d'un ancien déploiement sert de retour arrière.

| Environnement | Déclencheur | Pourquoi |
|---|---|---|
| **recette** | chaque commit de `main`, automatiquement | l'équipe voit la dernière version au plus vite |
| **production** | une version (tag Git), **manuellement** (`when: manual`) | une personne décide du moment |

Ici, « déployer » veut dire lancer le conteneur sur la machine du runner (par le socket Docker du chapitre 5). En entreprise, le même job appellerait `kubectl`, Helm, ou déclencherait Argo CD (cours GitOps) : le principe des environnements ne change pas.
