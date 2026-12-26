---
title: Mémo et ses métriques
points: 25
checks:
  - name: "Mémo répond sur le port 8080"
    run: |-
      curl -s http://127.0.0.1:8080/sante
    expect:
      contains: "\"statut\": \"ok\""
  - name: "Il expose ses métriques au format Prometheus"
    run: |-
      curl -s http://127.0.0.1:8080/metrics | grep -c "^# TYPE memo_"
    expect:
      gt: 2
hints:
  - "docker compose logs memo montre une ligne JSON par requête."
  - "docker compose ps doit afficher memo en « healthy »."
---

Récupère le projet : Mémo, avec ses métriques et ses logs JSON.

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/Coulibaly0586/pipeline.git /tmp/pipeline
git -C /tmp/pipeline sparse-checkout set projets/obs-memo
mkdir -p ~/memo-obs && cp -r /tmp/pipeline/projets/obs-memo ~/memo-obs/app && rm -rf /tmp/pipeline
cd ~/memo-obs
```

Le fichier `compose.yaml`, pour commencer avec Mémo seul :

```yaml
services:
  memo:
    build: ./app
    ports:
      - "8080:8080"
    restart: unless-stopped
```

```bash
docker compose up -d --build
curl -s http://127.0.0.1:8080/sante
curl -s -X POST -d '{"texte": "Observer plutôt que deviner"}' http://127.0.0.1:8080/notes
curl -s http://127.0.0.1:8080/metrics
docker compose logs memo
```

Lis les métriques : repère un **compteur** (`memo_http_requests_total`), une **jauge** (`memo_notes`) et un **histogramme** (les seaux `le="…"` de `memo_http_request_duration_seconds`).
