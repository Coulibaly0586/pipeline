## La demande

Une autre équipe a écrit **Mémo**, une petite API de notes en Python, et veut l'héberger sur ta plateforme, à côté de Nourri : même Traefik, même registre, mêmes règles. Elle te livre le code, sans Dockerfile ni Compose : c'est ton travail.

Ce qu'il faut savoir de Mémo :

| | |
|---|---|
| code | un seul fichier, `memo.py`, bibliothèque standard de Python 3.12 uniquement |
| démarrage | `python3 memo.py` |
| port | **8080** |
| santé | `GET /sante` répond `{"statut": "ok", …}` |
| données | les notes sont écrites dans le dossier `MEMO_DATA_DIR` (par défaut `./data`) |

Récupère le code dans `~/nourri/memo/` :

```bash
mkdir -p ~/nourri/memo && cd ~/nourri/memo
curl -fsSLO https://raw.githubusercontent.com/Coulibaly0586/pipeline/main/projets/obs-memo/memo.py
```

## Les règles du jeu

- Aucune commande n'est donnée pour la suite : tout a été vu dans les chapitres 10 à 36.
- Les vérifications regardent le **résultat** (l'image, le registre, les conteneurs), pas la façon d'y arriver.
- Ne touche pas à la stack `nourri` : Mémo a **sa propre** stack Compose, qui se branche sur le réseau de Traefik.

| Exigence | Chapitres |
|---|---|
| Dockerfile, utilisateur, healthcheck, `.dockerignore` | 10 à 15 |
| registre privé, tags | 16 à 19 |
| réseau externe, labels Traefik | 22 à 26, 33 |
| volume nommé | 28 |
| limites, redémarrage, healthcheck dans Compose | 08, 33, 34 |

> 💡 Pour un portfolio : pousse `~/nourri/memo/` (Dockerfile, `.dockerignore`, `compose.yaml`) dans un dépôt Git, avec un README qui explique tes choix : l'image de base, l'utilisateur, ce que vérifie le healthcheck, pourquoi un réseau externe.
