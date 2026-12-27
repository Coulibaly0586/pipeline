Une solution possible : celle du banc d'essai, appliquée et vérifiée automatiquement à chaque modification du cours. La tienne peut être différente et tout aussi juste : ce sont les vérifications qui comptent.

## Les choix importants

- Une image `python:3.12-slim`, un utilisateur créé dans l'image, un healthcheck en Python (pas de curl).
- Une stack `memo` à part, branchée sur le réseau **externe** `nourri_web` : Traefik la voit sans rien toucher à Nourri.
- L'image vient du registre : la stack ne la construit pas.

## Les fichiers

`memo/Dockerfile` :

```dockerfile
# Solution de référence du projet final Docker (le cours n'en donne pas : le banc en a une)
FROM python:3.12-slim
WORKDIR /app
RUN useradd --system --uid 10001 memo && install -d -o memo /app/data
COPY memo.py .
USER memo
ENV MEMO_DATA_DIR=/app/data PYTHONUNBUFFERED=1
EXPOSE 8080
HEALTHCHECK --interval=10s --timeout=3s --retries=3 \
  CMD ["python3", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/sante')"]
CMD ["python3", "memo.py"]
```

`memo/.dockerignore` :

```
data/
*.md
.git
__pycache__/
```

`memo/compose.yaml` :

```yaml
# Solution de référence du projet final Docker : une stack à part, branchée sur le Traefik de Nourri
name: memo

services:
  memo:
    image: registry.nourri.local:5000/memo:1.0.0
    restart: unless-stopped
    volumes:
      - notes:/app/data
    networks:
      - web
    deploy:
      resources:
        limits:
          memory: 128M
    labels:
      - traefik.enable=true
      - traefik.http.routers.memo.rule=Host(`memo.nourri.localhost`)
      - traefik.http.routers.memo.entrypoints=websecure
      - traefik.http.routers.memo.tls=true
      - traefik.http.services.memo.loadbalancer.server.port=8080

networks:
  web:
    name: nourri_web
    external: true

volumes:
  notes:
```
