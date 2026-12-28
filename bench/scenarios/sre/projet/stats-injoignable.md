# StatsInjoignable : stats ne répond plus à Prometheus

## Symptôme
Prometheus n'arrive plus à lire /metrics de stats depuis 30 secondes.

## Impact
stats est probablement indisponible pour tous. Critique.

## Diagnostic
1. `docker compose ps stats`
2. `docker compose logs --tail 30 stats`
3. `curl -s localhost:8081/sante`

## Remédiation
1. S'il est arrêté : `docker compose start stats`.
2. S'il redémarre en boucle : lire l'erreur, revenir à la version précédente.

## Escalade
Au bout de 10 minutes : la personne responsable de stats.
