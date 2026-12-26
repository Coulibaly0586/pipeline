## La demande

L'équipe d'observabilité livre un nouveau service : **Mémo observable**, une API de notes en Python qui expose des métriques Prometheus. Il a un Dockerfile, mais aucun pipeline. À toi d'écrire sa CI/CD, aux règles de l'équipe.

Ce qu'il faut savoir du service :

| | |
|---|---|
| code | `memo.py`, bibliothèque standard de Python 3.12 uniquement (pas de dépendances, pas de tests unitaires) |
| démarrage | `python3 memo.py` (écoute sur le port **8080**) |
| santé | `GET /sante` répond `{"statut": "ok", …}` |
| métriques | `GET /metrics` (format Prometheus, lignes `memo_…`) |
| image | `Dockerfile` fourni |

Prépare le dépôt :

```bash
python3 -c "import yaml" 2> /dev/null || sudo apt-get install -y python3-yaml   # les vérifications lisent le YAML
mkdir -p ~/memo-obs-ci && cd ~/memo-obs-ci && git init -q -b main
curl -fsSLO https://raw.githubusercontent.com/Coulibaly0586/pipeline/main/projets/obs-memo/memo.py
curl -fsSLO https://raw.githubusercontent.com/Coulibaly0586/pipeline/main/projets/obs-memo/Dockerfile
git add . && git commit -qm "Mémo observable, sans pipeline"
```

## Les règles du jeu

- Aucune commande n'est donnée pour le pipeline : tout a été vu dans les chapitres 1 à 6.
- Les vérifications analysent tes fichiers (`.github/workflows/ci.yml`, `.github/dependabot.yml`) avec actionlint et quelques règles de l'équipe.
- Sans test unitaire, le « test » est un **test de démarrage** : lancer le service, puis interroger `/sante` et `/metrics`.

| Exigence | Chapitre |
|---|---|
| déclencheurs, jobs, `needs` | 1, 2 |
| image, GHCR, `packages: write` | 3 |
| SHA, `permissions`, Dependabot, Trivy | 4 |
| tags `v*`, métadonnées de l'image | 5 |
| `concurrency`, `timeout-minutes` | ce projet : à chercher dans la documentation de GitHub Actions |

> 💡 Pour un portfolio : pousse `~/memo-obs-ci` sur GitHub, active la protection de `main`, et montre un run vert, puis une pull request où le pipeline bloque une erreur.
