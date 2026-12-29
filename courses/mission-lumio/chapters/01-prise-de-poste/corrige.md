## La démarche

On n'a rien changé à Mémo : on l'a fait tourner tel qu'en production, puis on a ajouté un observateur à côté, dans le même projet Compose, sans rien exposer de plus.

## La solution

```yaml
# compose.yaml : le service ajouté
  prometheus:
    image: prom/prometheus:v3.16.0
    volumes:
      - ./prometheus:/etc/prometheus:ro
    ports:
      - "127.0.0.1:9096:9090"
    restart: unless-stopped
```

```yaml
# prometheus/prometheus.yml
global:
  scrape_interval: 5s
  evaluation_interval: 5s

scrape_configs:
  - job_name: memo
    static_configs:
      - targets: ["memo:8080"]
```

## Les erreurs fréquentes

- **`localhost:8096` comme cible** : dans le conteneur de Prometheus, `localhost` est Prometheus lui-même. Mémo s'appelle `memo` dans le réseau du projet, sur son port interne 8080.
- **`"9096:9090"`** sans adresse : Prometheus devient joignable depuis tout le réseau, sans authentification.
- **Un second projet Compose** pour Prometheus, dans un autre dossier : il n'est pas dans le réseau de Mémo, et ne le trouve pas.
- **Croire Prometheus sur parole** : comparer une fois ses chiffres avec la réalité (l'API) évite de construire des alertes sur une mauvaise série.
