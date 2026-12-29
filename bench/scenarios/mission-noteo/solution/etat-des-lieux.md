# État des lieux : Mémo sur l'ancien serveur

## Composants
Un seul conteneur, memo, construit depuis ancien/app (python:3.12-slim, utilisateur memo, UID 10001).

## Données
Les notes sont dans /app/data/notes.json, sur le volume Docker ancien_memo_data : 6 notes au moment de l'état des lieux.
Le fichier appartient à l'utilisateur memo (UID 10001).

## Configuration
MEMO_VERSION=2.0.0, posée dans compose.yaml. MEMO_DATA_DIR=/app/data, posée dans l'image. Aucun secret.

## Exposition
Port 8080, publié sur 127.0.0.1 seulement. Sonde de santé : GET /sante (HEALTHCHECK de l'image).

## Risques de la migration
- Des notes écrites pendant la copie seraient perdues : arrêter l'ancien Mémo avant l'export.
- Le volume du cluster pourrait ne pas être inscriptible par l'UID 10001 : Mémo ne pourrait plus enregistrer.
- Deux Mémo qui écrivent le même fichier perdraient des notes : un seul réplica.
- Une coupure pendant une mise à jour : sondes de disponibilité, mise à jour progressive.
