> Chapitre « zéro » : rien à installer, uniquement des idées à bien comprendre. Tout le reste du cours s'appuie dessus, et le quiz vérifie que c'est acquis.

## 1. Le problème que Docker résout

« Ça marche sur ma machine » : une application dépend d'une version de Node, de bibliothèques système, de variables d'environnement… Sur un autre serveur, rien n'est pareil.

Docker **emballe l'application et tout ce dont elle a besoin** dans un paquet standard, l'**image**, qui tourne de la même façon partout où Docker est installé.

## 2. Un conteneur n'est pas une machine virtuelle

```
      MACHINE VIRTUELLE                    CONTENEUR
 ┌───────┐ ┌───────┐ ┌───────┐     ┌───────┐ ┌───────┐ ┌───────┐
 │ App A │ │ App B │ │ App C │     │ App A │ │ App B │ │ App C │
 │ Libs  │ │ Libs  │ │ Libs  │     │ Libs  │ │ Libs  │ │ Libs  │
 │ OS    │ │ OS    │ │ OS    │     └───────┘ └───────┘ └───────┘
 └───────┘ └───────┘ └───────┘     ┌─────────────────────────────┐
 ┌─────────────────────────────┐   │        Docker Engine        │
 │   Hyperviseur (VMware…)     │   ├─────────────────────────────┤
 ├─────────────────────────────┤   │  OS hôte (UN SEUL noyau)    │
 │         Matériel            │   ├─────────────────────────────┤
 └─────────────────────────────┘   │          Matériel           │
                                   └─────────────────────────────┘
```

| | Machine virtuelle | Conteneur |
|---|---|---|
| Noyau | un par VM | **partage celui de l'hôte** |
| Taille | Go | Mo |
| Démarrage | minutes | secondes |
| Isolation | forte (matérielle) | logicielle (namespaces et cgroups) |

**Un conteneur n'est qu'un processus Linux isolé.** Pas de « mini-OS » qui démarre. L'isolation vient de deux mécanismes du noyau, détaillés au chapitre 08 : les **namespaces** (ce que le processus voit) et les **cgroups** (ce qu'il consomme).

## 3. Les 4 objets de base

| Objet | Analogie | Définition |
|---|---|---|
| **Image** | un moule | modèle en **lecture seule**, fait de couches (layers) |
| **Conteneur** | l'objet moulé | une **instance qui tourne**, avec une couche en écriture par-dessus l'image |
| **Registre** | une bibliothèque | serveur qui stocke les images (Docker Hub, registre privé) |
| **Dockerfile** | la recette écrite | fichier texte qui décrit comment construire l'image |

```
 Dockerfile ──docker build──► Image ──docker run──► Conteneur
                                │ ▲
                    docker push │ │ docker pull
                                ▼ │
                             Registre
```

Une image donne autant de conteneurs que l'on veut.

## 4. L'anatomie : qui fait quoi

```
 docker (CLI) ──API REST──► dockerd ──► containerd ──► shim ──► runc ──► ton processus
   le client    (socket      le daemon    cycle de vie   garde le   crée namespaces
             docker.sock)                               conteneur  et cgroups, puis s'arrête
```

- **Le client `docker`** : la commande que tu tapes. Il ne fait rien lui-même, il envoie des requêtes HTTP à l'API.
- **`dockerd`, le daemon** : le cerveau. Images, réseaux, volumes, build. Il écoute sur `/var/run/docker.sock`.
- **containerd** : gère le cycle de vie des conteneurs (démarrer, arrêter, télécharger les images).
- **runc** : petit outil standard qui crée réellement le conteneur via le noyau.

Le client et le daemon peuvent être sur **deux machines différentes** : le chapitre 07 sécurise cet accès.

## 5. La norme OCI

L'*Open Container Initiative* standardise les formats d'**image** et de **runtime**. Une image construite par Docker tourne aussi avec Podman ou Kubernetes.

## 6. Le cours et la certification DCA

Domaines de l'examen : orchestration (25 %), images et registres (20 %), installation et configuration (15 %), réseau (15 %), sécurité (15 %), stockage (10 %). Ce cours couvre tout sauf l'orchestration.

## Et le projet Nourri ?

Au départ, Next.js, Strapi et PostgreSQL seraient installés **à la main** sur un serveur (Node installé à la main, Postgres via apt…). À la fin, **chaque service sera une image**, et toute la stack démarrera avec une seule commande.
