# Mémo observable : le projet du cours Observabilité

L'API de notes du cours Linux, avec des **métriques Prometheus** (`/metrics`), un **log JSON** par requête et un **mode chaos** (`POST /chaos`) pour provoquer erreurs et lenteur, et tester les alertes. Bibliothèque standard uniquement.

```bash
docker build -t memo-obs .
docker run --rm -p 8080:8080 memo-obs
curl -s localhost:8080/metrics
curl -s -X POST -d '{"taux_erreur": 0.5}' localhost:8080/chaos
```
