## Les prérequis

| | Minimum | Recommandé (stack Nourri) |
|---|---|---|
| CPU | 2 cœurs | 4 cœurs |
| RAM | 2 Go | 4 Go |
| Disque | 20 Go | 50 Go et plus |

**Le disque est critique** : tout Docker vit dans `/var/lib/docker` (images, layers, volumes, conteneurs). Sans limite, logs et images saturent le disque système, et le serveur entier tombe. En production, on dédie une partition à Docker (`data-root`, chapitre 04).

## Docker Engine n'est pas Docker Desktop

- **Docker Engine** (`docker-ce`) : pour les serveurs Linux. C'est ce qu'on installe.
- **Docker Desktop** : application Windows / macOS qui cache une VM Linux. Pas pour la production.

## Les paquets installés

| Paquet | Rôle |
|---|---|
| `docker-ce` | le daemon `dockerd` |
| `docker-ce-cli` | la commande `docker` |
| `containerd.io` | containerd et runc |
| `docker-buildx-plugin` | le moteur de build moderne (BuildKit) |
| `docker-compose-plugin` | `docker compose` (v2, avec un espace) |

**Toujours le dépôt officiel de Docker.** Les paquets de la distribution (`docker.io`, `docker-compose`, `podman-docker`) sont souvent anciens et **entrent en conflit** : on les retire d'abord.

> ⚠️ **Le groupe `docker`** : le socket `/var/run/docker.sock` appartient à `root:docker`. Ajouter un utilisateur au groupe lui évite `sudo`, mais **équivaut à lui donner les droits root** : `docker run -v /:/host …` donne accès à tout le disque de l'hôte.

## Les erreurs les plus fréquentes

| Symptôme | Cause | Solution |
|---|---|---|
| paquets en conflit, `Signed-By` en double | ancien `docker.io` ou ancien dépôt | retirer les paquets, supprimer l'ancien `.list` |
| `NO_PUBKEY`, `GPG error` | clé GPG absente ou URL debian/ubuntu mélangées | refaire l'ajout de la clé, vérifier l'URL |
| `Cannot connect to the Docker daemon` | service arrêté | `sudo systemctl enable --now docker` |
| `permission denied … docker.sock` | utilisateur hors du groupe docker | `usermod -aG docker $USER`, puis reconnexion |
