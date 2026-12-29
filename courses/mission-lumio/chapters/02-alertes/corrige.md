## La démarche

Deux alertes seulement, toutes deux sur ce que vivent les clients, et testées dans les deux sens : elles sonnent quand il faut, et se taisent quand tout va bien.

## Les règles

```yaml
# prometheus/alertes.yml
groups:
  - name: memo
    rules:
      - alert: MemoIndisponible
        expr: up{job="memo"} == 0
        for: 1m
        labels:
          severity: critique
        annotations:
          summary: "Mémo ne répond plus : vérifier le conteneur et ses journaux"
      - alert: MemoNotesDisparues
        expr: memo_notes < max_over_time(memo_notes[1h])
        for: 1m
        labels:
          severity: critique
        annotations:
          summary: "Des notes ont disparu : protéger les données avant toute autre action"
```

Et dans `prometheus.yml` : `rule_files: [alertes.yml]`.

## Les tests

```yaml
# prometheus/alertes-test.yml
rule_files:
  - alertes.yml
evaluation_interval: 1m

tests:
  - interval: 1m
    input_series:
      - series: 'up{job="memo", instance="memo:8080"}'
        values: '1 0 0 0'
    alert_rule_test:
      - eval_time: 3m
        alertname: MemoIndisponible
        exp_alerts:
          - exp_labels: { severity: critique, job: memo, instance: "memo:8080" }
            exp_annotations:
              summary: "Mémo ne répond plus : vérifier le conteneur et ses journaux"

  - interval: 1m
    input_series:
      - series: 'memo_notes{job="memo", instance="memo:8080"}'
        values: '6 6 2 2 2 2'
    alert_rule_test:
      - eval_time: 4m
        alertname: MemoNotesDisparues
        exp_alerts:
          - exp_labels: { severity: critique, job: memo, instance: "memo:8080" }
            exp_annotations:
              summary: "Des notes ont disparu : protéger les données avant toute autre action"

  - interval: 1m
    input_series:
      - series: 'memo_notes{job="memo", instance="memo:8080"}'
        values: '6 7 8 9 10'
    alert_rule_test:
      - eval_time: 4m
        alertname: MemoNotesDisparues
        exp_alerts: []
```

## Les erreurs fréquentes

- **`memo_notes == 0`** : l'alerte ne sonne que si **toutes** les notes disparaissent. Il suffit qu'un client en écrive une nouvelle pour qu'elle se taise… alors que les anciennes sont toujours introuvables.
- **Pas de `for`** : un redémarrage de quelques secondes déclenche l'alerte, et l'équipe apprend à l'ignorer.
- **Un résumé qui décrit sans guider** (« memo_notes a baissé ») : à 3 h du matin, on veut savoir **quoi faire en premier**.
- **Tester seulement le déclenchement** : une règle qui sonne tout le temps passe aussi ce test-là.
