> Rappel : le storage driver (chapitre 05) gère les **layers des images**. Ici, on parle des **données** qui doivent survivre aux conteneurs.

## Block storage

- Stockage **bas niveau** : un disque vu comme une suite de **blocs** (disque local, SAN, iSCSI, disque cloud).
- On le formate (ext4, xfs) puis on le monte.
- **Haute performance**, faible latence, écritures aléatoires rapides : **idéal pour une base de données**.
- En général attaché à **une seule machine** à la fois.

## Object storage

- Des **objets** (fichiers + métadonnées + identifiant) accessibles par une **API HTTP** : S3, Swift, Azure Blob…
- Pas de système de fichiers : un objet s'adresse par une **URL**.
- Capacité quasi illimitée, accessible **de partout**, moins performant en écriture aléatoire.
- **Idéal pour les fichiers statiques, les médias, les envois d'utilisateurs, les sauvegardes.**

| | Block | Object |
|---|---|---|
| Accès | système de fichiers monté | API HTTP |
| Performance | ⚡ élevée | moyenne |
| Partage entre machines | difficile | natif |
| Dans Nourri | `postgres_data` | candidat : `strapi_uploads` |

## Le choix pour Nourri

- **`postgres_data`** : un volume sur **le disque local** de la machine (stockage bloc).
- **`strapi_uploads`** : local aujourd'hui, **candidat au stockage objet** demain. Avec plusieurs serveurs Strapi, tous liraient les mêmes fichiers dans un bucket S3 (plugin `@strapi/provider-upload-aws-s3`).

> ⚠️ « S3 » désigne autant le service d'AWS que **l'API** qu'il a rendue standard. De nombreux logiciels libres (SeaweedFS, Garage, RustFS…) parlent cette API : le même outil `aws` fonctionne avec tous.
