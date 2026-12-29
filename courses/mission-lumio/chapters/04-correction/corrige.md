## La démarche

La cause racine n'est pas « l'équipe de développement a changé un chemin » : c'est que la production **dépendait d'un réglage interne à l'image**, et que **rien ne vérifiait** l'emplacement des données au déploiement. On corrige les deux.

## Le service Mémo corrigé

```yaml
services:
  memo:
    build: ./app
    image: lumio-memo:${MEMO_VERSION}
    environment:
      MEMO_VERSION: ${MEMO_VERSION}
      MEMO_DATA_DIR: /app/data          # la production décide, au même endroit que le volume
    volumes:
      - memo_data:/app/data
    ports:
      - "127.0.0.1:8096:8080"
    healthcheck:
      test: ["CMD", "python3", "-c", "import os, urllib.request; assert os.path.ismount(os.environ['MEMO_DATA_DIR']), 'données hors volume'; urllib.request.urlopen('http://127.0.0.1:8080/sante')"]
      interval: 10s
      timeout: 3s
      retries: 3
    restart: unless-stopped
```

```bash
sed -i 's/^MEMO_VERSION=.*/MEMO_VERSION=2.2.0/' .env
docker compose up -d --build --wait
```

## L'essai du garde-fou

```bash
docker run -d --name memo-essai \
  --health-cmd "python3 -c \"import os, urllib.request; assert os.path.ismount(os.environ['MEMO_DATA_DIR']); urllib.request.urlopen('http://127.0.0.1:8080/sante')\"" \
  --health-interval 2s --health-retries 3 lumio-memo:2.2.0
sleep 15
docker inspect -f '{{.State.Health.Status}}' memo-essai | tee livrables/essai-garde-fou.txt   # unhealthy
docker rm -f memo-essai
```

## Les erreurs fréquentes

- **Un contrôle de santé qui ne regarde que le volume** : Mémo planté mais volume monté, et le conteneur reste `healthy`.
- **Le garde-fou jamais essayé** : une faute de frappe dans la commande, et il échoue… toujours, ou jamais. On ne le découvre qu'au prochain incident.
- **Copier les notes de `/app/data` vers `/var/lib/memo`** dans le conteneur : ça marche jusqu'à la prochaine recréation.
- **Demander à l'équipe de développement de « remettre l'ancien chemin »** : la 2.3.0 changera autre chose. C'est la production qui doit fixer ce dont elle dépend.
