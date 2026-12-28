# StatsErreurs : plus de 5 % des requêtes de stats échouent

## Symptôme
Plus de 5 % des réponses de stats sont des erreurs 5xx, sur une minute.

## Impact
Les tableaux de statistiques ne s'affichent plus pour une partie des utilisateurs. Critique : l'astreinte de l'équipe stats intervient.

## Diagnostic
1. L'ampleur : `curl -sG localhost:9090/api/v1/query --data-urlencode 'query=sum by (route) (rate(memo_http_requests_total{job="stats", code=~"5.."}[1m]))'`
2. Les journaux : `docker compose logs --tail 50 stats | grep '"code": 5'`
3. Le mode chaos : `curl -s localhost:8081/chaos`

## Remédiation
1. Si le mode chaos est actif : `curl -s -X POST -d '{}' localhost:8081/chaos`.
2. Sinon : `docker compose restart stats`, puis revenir à la version précédente si l'erreur persiste.

## Escalade
Au bout de 15 minutes : la personne responsable de stats, puis l'équipe plateforme.
