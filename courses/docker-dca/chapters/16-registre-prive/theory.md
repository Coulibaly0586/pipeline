## Pourquoi un registre privé ?

- **Docker Hub est public** : les images de Nourri, c'est-à-dire le code de l'entreprise, n'ont rien à y faire.
- Un registre privé donne le **contrôle total** sur les images de production : accès, rétention, emplacement.
- C'est le prérequis de la signature (chapitre 20) et du déploiement sur les serveurs.

## Docker Distribution

- L'image officielle **`registry`** (projet CNCF « Distribution ») : un serveur HTTP qui implémente l'**API V2**.
- Port **5000** par défaut. Données dans `/var/lib/registry`, **à mettre dans un volume**.
- `registry:2` est la version historique, présente partout ; `registry:3` la version récente (configuration dans `/etc/distribution/config.yml`).
- Alternatives « entreprise » avec interface web : Harbor, Nexus, GitLab Registry.

## Le nom d'une image décortiqué

```
  localhost:5000 / nourri-nextjs : 1.0.0
  └── registre ─┘  └── dépôt ──┘   └tag┘
```

- **Sans** registre dans le nom, c'est Docker Hub (`docker.io/library/…`).
- Pour pousser vers ton registre, il faut **re-taguer** l'image avec son adresse : `docker tag` ne copie rien, il ajoute une étiquette.

## HTTP ou HTTPS ?

> ⚠️ Docker **refuse** de parler en HTTP à un registre… **sauf sur `localhost`**. Pour un registre HTTP sur une autre adresse, il faut le déclarer dans `insecure-registries` (daemon.json). La vraie solution est TLS, au chapitre 21.

## L'API V2 en deux URL

```bash
curl http://localhost:5000/v2/_catalog                 # la liste des dépôts
curl http://localhost:5000/v2/<dépôt>/tags/list        # les tags d'un dépôt
```
