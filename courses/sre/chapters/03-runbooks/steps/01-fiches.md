---
title: Une fiche par alerte
points: 45
checks:
  - name: "Chaque alerte de Mémo a un résumé, une description et un runbook"
    run: |-
      curl -s http://127.0.0.1:9090/api/v1/rules | python3 -c "import json, sys; r=[x for g in json.load(sys.stdin)['data']['groups'] for x in g['rules'] if x['type'] == 'alerting' and x['name'].startswith('Memo')]; print(len(r), all({'summary', 'description', 'runbook_url'} <= set(x['annotations']) for x in r))"
    expect:
      equals: "3 True"
  - name: "Chaque runbook cité existe dans runbooks/"
    run: |-
      curl -s http://127.0.0.1:9090/api/v1/rules | python3 -c "import json, os, sys; r=[x['annotations'].get('runbook_url', '') for g in json.load(sys.stdin)['data']['groups'] for x in g['rules'] if x['type'] == 'alerting' and x['name'].startswith('Memo')]; print([u for u in r if not (u.startswith('runbooks/') and os.path.isfile(u))])"
    expect:
      equals: "[]"
  - name: "Chaque runbook a les cinq sections"
    run: |-
      for f in runbooks/*.md; do n=$(grep -cE '^## (Symptôme|Impact|Diagnostic|Remédiation|Escalade)$' "$f"); [ "$n" = 5 ] || echo "$f : $n sections"; done; echo "fin"
    expect:
      equals: "fin"
hints:
  - "Le chemin de runbook_url est relatif au dossier ~/memo-sre : runbooks/memo-erreurs.md."
  - "Prometheus relit ses règles au redémarrage : docker compose restart prometheus."
---

Les fiches, dans `runbooks/`. Celle de `MemoErreurs`, `runbooks/memo-erreurs.md` :

```bash
mkdir -p ~/memo-sre/runbooks
```

```markdown
# MemoErreurs : plus de 5 % des requêtes de Mémo échouent

## Symptôme
Plus de 5 % des réponses de Mémo sont des erreurs 5xx, sur une minute.

## Impact
Des utilisateurs voient des erreurs en lisant ou en ajoutant des notes. Critique : l'astreinte intervient tout de suite.

## Diagnostic
1. L'ampleur : `curl -sG localhost:9090/api/v1/query --data-urlencode 'query=sum by (route) (rate(memo_http_requests_total{code=~"5.."}[1m]))'`
2. Les journaux : `docker compose logs --tail 50 memo | grep '"code": 5'`
3. Un changement récent ? Le mode chaos : `curl -s localhost:8080/chaos`

## Remédiation
1. Arrêter la douleur : si le mode chaos est actif, `curl -s -X POST -d '{}' localhost:8080/chaos`.
2. Sinon, revenir à la version précédente de Mémo, ou le redémarrer : `docker compose restart memo`.
3. Vérifier que l'alerte se résout dans Alertmanager.

## Escalade
Au bout de 15 minutes sans amélioration : appeler la personne responsable de Mémo (équipe produit).
```

Celle de `MemoInjoignable`, `runbooks/memo-injoignable.md` :

```markdown
# MemoInjoignable : Mémo ne répond plus à Prometheus

## Symptôme
Prometheus n'arrive plus à lire /metrics de Mémo depuis 30 secondes.

## Impact
Mémo est probablement indisponible pour tous. Critique.

## Diagnostic
1. Le conteneur tourne-t-il ? `docker compose ps memo`
2. Ses derniers journaux : `docker compose logs --tail 30 memo`
3. Répond-il en direct ? `curl -s localhost:8080/sante`

## Remédiation
1. S'il est arrêté : `docker compose start memo`.
2. S'il redémarre en boucle : lire l'erreur dans les journaux, revenir à la version précédente.

## Escalade
Au bout de 10 minutes : l'équipe produit, et l'équipe plateforme si la machine elle-même est en cause.
```

Celle de `MemoLent`, `runbooks/memo-lent.md` :

```markdown
# MemoLent : 5 % des requêtes prennent plus d'une demi-seconde

## Symptôme
Le 95e centile du temps de réponse de Mémo dépasse 0,5 s, sur une minute.

## Impact
Mémo répond, mais lentement. Avertissement : à traiter aux heures de bureau, sauf si ça empire.

## Diagnostic
1. Quelle route ? `curl -sG localhost:9090/api/v1/query --data-urlencode 'query=histogram_quantile(0.95, sum by (le, route) (rate(memo_http_request_duration_seconds_bucket[1m])))'`
2. Le mode chaos ajoute-t-il de la latence ? `curl -s localhost:8080/chaos`

## Remédiation
1. Si c'est le mode chaos : `curl -s -X POST -d '{}' localhost:8080/chaos`.
2. Sinon, ouvrir un ticket avec les mesures, pour l'équipe produit.

## Escalade
Si le 95e centile dépasse 2 s ou que des erreurs apparaissent : c'est MemoErreurs, l'astreinte prend la main.
```

Puis relie chaque alerte à sa fiche : remplace `prometheus/alertes.yml` par cette version, où chaque règle a une `description` (avec la valeur mesurée) et son `runbook_url`.

```yaml
groups:
  - name: memo
    rules:
      - alert: MemoInjoignable
        expr: up{job="memo"} == 0
        for: 30s
        labels:
          severity: critique
        annotations:
          summary: "Mémo ne répond plus"
          description: "Prometheus n'arrive plus à lire /metrics de {{ $labels.instance }}."
          runbook_url: "runbooks/memo-injoignable.md"

      - alert: MemoErreurs
        expr: sum(rate(memo_http_requests_total{job="memo", code=~"5.."}[1m])) / sum(rate(memo_http_requests_total{job="memo"}[1m])) > 0.05
        for: 30s
        labels:
          severity: critique
        annotations:
          summary: "Plus de 5 % des requêtes de Mémo échouent"
          description: "{{ $value | humanizePercentage }} d'erreurs sur une minute."
          runbook_url: "runbooks/memo-erreurs.md"

      - alert: MemoLent
        expr: histogram_quantile(0.95, sum by (le) (rate(memo_http_request_duration_seconds_bucket{job="memo"}[1m]))) > 0.5
        for: 30s
        labels:
          severity: avertissement
        annotations:
          summary: "5 % des requêtes de Mémo prennent plus d'une demi-seconde"
          description: "95e centile : {{ $value | humanizeDuration }}."
          runbook_url: "runbooks/memo-lent.md"
```

```bash
cd ~/memo-sre
docker compose exec prometheus promtool check rules /etc/prometheus/alertes.yml
docker compose restart prometheus
```
