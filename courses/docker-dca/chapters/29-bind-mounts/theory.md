## Bind mount ou volume nommé ?

| | Bind mount | Volume nommé |
|---|---|---|
| Syntaxe | `-v /chemin/absolu:/chemin` (ou `./relatif` en Compose) | `-v nom:/chemin` |
| Emplacement | **où tu veux** sur l'hôte | `/var/lib/docker/volumes/` |
| Géré par | toi (fichiers visibles et modifiables directement) | Docker |
| Dépend de l'hôte | ✅ chemin, droits, UID : moins portable | ❌ portable |
| Contenu de l'image | ❌ **masqué** | ✅ copié si le volume est vide |
| Idéal pour | **configuration**, code en développement | **données** de l'application |

- `:ro` = **lecture seule** : le conteneur ne peut pas modifier le fichier de l'hôte. À utiliser pour toute configuration.
- Si le chemin de l'hôte n'existe pas, `-v` crée un **dossier** vide (piège si tu voulais monter un fichier) ; `--mount` renvoie une erreur.
- Monter `/var/run/docker.sock` donne le contrôle de Docker au conteneur. Traefik en a besoin pour lire les labels : en `:ro`.

## Les cas d'usage pour Nourri

- ✅ **Configuration de Traefik** : `traefik.yml` et les certificats, montés depuis l'hôte en lecture seule.
- ✅ **Développement** : le code source monté pour le rechargement à chaud.
- ❌ **Jamais les données de PostgreSQL**.

> ⚠️ Les données d'une base dans un bind mount, ce sont des problèmes de droits (UID 70 dans postgres-alpine), de performances (surtout sous Docker Desktop), et une suppression accidentelle à portée d'un `rm -rf`. Pour les données : un **volume nommé**.

## Traefik en deux couches de configuration

- **Statique** (`traefik.yml`) : les points d'entrée (ports 80 et 443) et les sources de configuration. Lue au démarrage.
- **Dynamique** : les routes. Elles viennent des **labels** des conteneurs (provider docker) et de fichiers (provider file), rechargés **à chaud**.
