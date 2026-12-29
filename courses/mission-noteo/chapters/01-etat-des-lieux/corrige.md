## La démarche

Avant d'écrire une ligne de Kubernetes, on a fait tourner l'existant **tel qu'il est**, avec ses données, et on a écrit ce qu'on a vu. C'est ce document qui évite les mauvaises surprises de la bascule.

## Un état des lieux qui tient la route

```markdown
## Composants
Un seul conteneur, memo, construit depuis ancien/app (Dockerfile : python:3.12-slim, utilisateur memo, UID 10001).

## Données
Les notes sont dans /app/data/notes.json, sur le volume Docker ancien_memo_data. 6 notes au moment de l'état des lieux.
Le fichier appartient à l'utilisateur memo (UID 10001) : le nouveau stockage devra lui laisser le droit d'écrire.

## Configuration
MEMO_VERSION=2.0.0 (posée dans compose.yaml). MEMO_DATA_DIR=/app/data (posée dans l'image). Aucun secret.

## Exposition
Port 8080, publié sur 127.0.0.1 seulement. Sonde de santé : GET /sante (HEALTHCHECK de l'image, toutes les 10 s).

## Risques de la migration
- Perdre des notes écrites pendant la copie : arrêter l'ancien Mémo avant d'exporter, ou recopier après l'arrêt.
- Le volume du cluster n'est pas inscriptible par l'UID 10001 : Mémo ne pourrait plus enregistrer (fsGroup).
- Deux Mémo écrivent le même fichier pendant une mise à jour : un seul réplica, et un stockage partagé sur un seul nœud.
- Une coupure pendant la bascule ou une mise à jour : sondes de disponibilité, et mise à jour progressive.
```

## Les erreurs fréquentes

- **Commencer par les manifestes.** On découvre alors le volume (ou l'UID) au moment de la bascule, en production.
- **Oublier le nombre de notes.** Sans chiffre de départ, impossible de prouver qu'on n'a rien perdu.
- **Des risques sans conséquence** (« les droits ») : on ne sait pas quoi vérifier. Écris la conséquence, et la parade.
