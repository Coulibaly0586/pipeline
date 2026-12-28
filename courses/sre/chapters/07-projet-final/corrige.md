Une solution possible : celle du banc d'essai, appliquée et vérifiée automatiquement à chaque modification du cours. La tienne peut être différente et tout aussi juste : ce sont les vérifications qui comptent.

## Les choix importants

- Les règles de stats filtrent sur `job="stats"` : mêmes noms de métriques que Mémo, mais pas les mêmes alertes.
- Le label `equipe: stats` porte le routage : la route de l'équipe passe avant la route générale `severity="critique"`.
- Le receiver `stats-astreinte` envoie aussi la résolution (`send_resolved`), dont le post-mortem tire la durée.
- Le post-mortem d'un exercice reste sans reproche : il teste le système (routage, fiche), pas les personnes.

## Les fichiers

`compose.yaml (service ajouté)` :

```yaml
  stats:
    build: ./app
    environment:
      MEMO_VERSION: stats-1.0
    ports:
      - "127.0.0.1:8081:8080"
    restart: unless-stopped
```

`prometheus/prometheus.yml (job ajouté)` :

```yaml
  - job_name: stats
    static_configs:
      - targets: [stats:8080]
```

`prometheus/alertes.yml (groupe ajouté)` :

```yaml
  - name: stats
    rules:
      - alert: StatsInjoignable
        expr: up{job="stats"} == 0
        for: 30s
        labels:
          severity: critique
          equipe: stats
        annotations:
          summary: "stats ne répond plus"
          description: "Prometheus n'arrive plus à lire /metrics de {{ $labels.instance }}."
          runbook_url: "runbooks/stats-injoignable.md"

      - alert: StatsErreurs
        expr: sum(rate(memo_http_requests_total{job="stats", code=~"5.."}[1m])) / sum(rate(memo_http_requests_total{job="stats"}[1m])) > 0.05
        for: 30s
        labels:
          severity: critique
          equipe: stats
        annotations:
          summary: "Plus de 5 % des requêtes de stats échouent"
          description: "{{ $value | humanizePercentage }} d'erreurs sur une minute."
          runbook_url: "runbooks/stats-erreurs.md"
```

`runbooks/stats-erreurs.md` :

```markdown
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
```

`runbooks/stats-injoignable.md` :

```markdown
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
```

`alertmanager/alertmanager.yml (route ajoutée)` :

```yaml
    - matchers: ['equipe="stats"']
      receiver: stats-astreinte
```

`alertmanager/alertmanager.yml (receiver ajouté)` :

```yaml
  - name: stats-astreinte
    webhook_configs:
      - url: http://bipeur:9000/stats
        send_resolved: true
```

`incident/postmortem-stats.md` :

```markdown
# Post-mortem : exercice de panne sur stats

## Résumé
Exercice prévu (game day) : le mode chaos de stats a produit 50 % d'erreurs. L'astreinte de l'équipe stats a été prévenue, et a réglé la panne avec la fiche stats-erreurs.

## Impact
Durée : DUREE min
Requêtes en erreur : ERREURS
Utilisateurs touchés : aucun en vrai (exercice) ; tous ceux de stats si la panne avait été réelle.

## Chronologie
- HEURE Mode chaos activé sur stats (début de l'exercice).
- HEURE Alerte StatsErreurs reçue sur le canal stats, pas sur celui de Mémo.
- HEURE Fiche stats-erreurs suivie : le mode chaos est actif.
- HEURE Mode chaos désactivé.
- HEURE Alerte StatsErreurs résolue.

## Cause racine
- stats renvoyait des erreurs. Pourquoi ?
- Le mode chaos était actif. Pourquoi ?
- C'était l'exercice prévu. Pourquoi l'exercice ?
- Vérifier que l'astreinte de stats est bien séparée de celle de Mémo. Pourquoi ?
- Une alerte mal routée réveillerait la mauvaise équipe.

## Ce qui a bien marché
- L'alerte est arrivée sur le canal stats, et seulement là.
- La fiche donnait la bonne remédiation du premier coup.

## Ce qui a moins bien marché
- Aucune alerte ne signale qu'un mode chaos reste actif après un exercice.

## Actions
| Action | Responsable | Échéance |
|---|---|---|
| Une alerte StatsChaosActif, gravité avertissement | Équipe stats | 2027-01-20 |
| Un exercice de panne sur stats chaque trimestre | Équipe stats | 2027-03-31 |
```
