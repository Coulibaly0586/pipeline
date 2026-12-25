## Pod, ReplicaSet, Deployment

| Objet | Rôle |
|---|---|
| **Pod** | la plus petite unité : un ou plusieurs conteneurs qui partagent réseau et volumes. Éphémère. |
| **ReplicaSet** | garantit qu'un nombre de pods identiques tourne en permanence |
| **Deployment** | gère les ReplicaSets : réplicas, **mises à jour progressives**, retour arrière |

On ne crée presque jamais un pod à la main : on décrit un **Deployment**, qui crée le ReplicaSet, qui crée les pods.

## Les sondes

| Sonde | Question | Si elle échoue |
|---|---|---|
| **readinessProbe** | le pod est-il prêt à recevoir du trafic ? | il est retiré du Service (plus de trafic) |
| **livenessProbe** | le conteneur est-il encore vivant ? | il est **redémarré** |

## Ressources

- `requests` : ce que le pod réserve (le scheduler s'en sert pour choisir un nœud) ;
- `limits` : le plafond (au-delà de la mémoire, le conteneur est tué : `OOMKilled`).

## Sécurité du conteneur

`securityContext` : `runAsNonRoot: true`, `allowPrivilegeEscalation: false`, `readOnlyRootFilesystem: true`, `capabilities.drop: [ALL]`. Les mêmes principes que le durcissement Compose et systemd des autres cours.

## Les étiquettes (labels)

Tout se relie par **étiquettes** : le Deployment sélectionne ses pods par `app: memo`, le Service aussi (chapitre 3). Une faute de frappe dans une étiquette, et plus rien ne se trouve.
