## GitHub Container Registry

**GHCR** (`ghcr.io`) est le registre d'images de GitHub. Pour un pipeline, il a un gros avantage : il accepte le **jeton automatique** du workflow, `GITHUB_TOKEN`, sans secret à créer.

## Le jeton du pipeline et ses permissions

`GITHUB_TOKEN` est créé pour chaque exécution et expire à la fin. Ses droits se règlent avec `permissions:`. Pour publier une image, le job a besoin de `packages: write`, et seulement lui.

## Étiqueter automatiquement

`docker/metadata-action` calcule les étiquettes à partir du contexte :

| Règle | Exemple d'étiquette |
|---|---|
| `type=ref,event=branch` | `main` |
| `type=sha` | `sha-3f2a9c1` (le commit exact : idéal pour revenir en arrière) |
| `type=semver,pattern={{version}}` | `1.0.0`, pour un tag `v1.0.0` (chapitre 5) |

Il ajoute aussi les **labels OCI** standard (dépôt source, commit, date) : on retrouve d'où vient une image.

## Ne pas publier depuis une pull request

Une pull request peut venir de n'importe qui. Le pipeline **construit** l'image (pour vérifier que le Dockerfile fonctionne) mais ne la **publie** pas :

```yaml
push: ${{ github.event_name != 'pull_request' }}
```

`docker/build-push-action` avec le cache `type=gha` réutilise les couches d'un pipeline à l'autre : un build sans changement prend quelques secondes.
