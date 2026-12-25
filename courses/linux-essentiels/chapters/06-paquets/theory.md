## Un paquet

Un **paquet** contient un logiciel, ses fichiers de configuration, ses scripts d'installation et la **liste de ses dépendances**. Le gestionnaire de paquets les télécharge depuis des **dépôts** signés, les installe et les met à jour.

| Famille | Distributions | Paquets | Outil |
|---|---|---|---|
| Debian | Debian, Ubuntu | `.deb` | `apt` (et `dpkg` en dessous) |
| Red Hat | RHEL, Rocky, Alma, Fedora | `.rpm` | `dnf` (et `rpm` en dessous) |

## Les commandes apt

| Commande | Rôle |
|---|---|
| `sudo apt update` | rafraîchir la **liste** des paquets disponibles (n'installe rien) |
| `sudo apt install nginx` | installer (avec les dépendances) |
| `sudo apt upgrade` | mettre à jour ce qui est installé |
| `apt search`, `apt show nginx` | chercher, décrire |
| `apt list --installed`, `apt list --upgradable` | lister |
| `sudo apt remove` / `purge` | désinstaller (purge supprime aussi la configuration) |
| `sudo apt autoremove` | retirer les dépendances devenues inutiles |
| `dpkg -L nginx` | les fichiers installés par un paquet |

## Manuel ou automatique ?

apt distingue les paquets **installés à la main** (`apt-mark showmanual`) des **dépendances** tirées automatiquement. `autoremove` ne supprime que ces dernières, quand plus rien n'en a besoin.

## Maîtriser les mises à jour

- `apt-mark hold paquet` : bloquer une version (une base de données qu'on veut migrer soi-même) ; `unhold` pour libérer.
- **unattended-upgrades** : applique automatiquement les **mises à jour de sécurité**. Sur un serveur, c'est le minimum.

> ⚠️ Toujours `apt update` avant `apt install` : sinon apt cherche des versions qui ont disparu des dépôts, et l'installation échoue.
