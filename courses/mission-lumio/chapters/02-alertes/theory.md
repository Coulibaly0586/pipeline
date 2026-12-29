## Alerter sur ce que voient les clients

Une bonne alerte répond à la question : « **un client est-il en train de souffrir ?** » Pour Mémo, deux réponses :

| Alerte | Condition | Pourquoi |
|---|---|---|
| `MemoIndisponible` | Prometheus ne joint plus Mémo (`up` vaut 0) depuis 1 minute | plus personne ne peut lire ses notes |
| `MemoNotesDisparues` | le nombre de notes **a baissé** par rapport à son maximum de la dernière heure, depuis 1 minute | Mémo ne permet pas de supprimer une note : une baisse, c'est une perte de données |

La seconde est une alerte **métier** : elle ne regarde pas la machine, mais les données des clients. Elle se construit avec `max_over_time`, qui donne la plus grande valeur d'une série sur une période.

La durée (`for: 1m`) évite de réveiller quelqu'un pour une seconde de flottement pendant un redémarrage.

## Une alerte non testée est une supposition

Une alerte qui ne s'est jamais déclenchée peut très bien **ne jamais se déclencher** : une faute dans le nom d'une série, un label oublié, et elle reste muette le jour où on en a besoin. `promtool test rules` rejoue des séries **inventées** et vérifie ce que font les règles :

```yaml
tests:
  - interval: 1m
    input_series:
      - series: 'up{job="memo", instance="memo:8080"}'
        values: '1 0 0 0'          # une valeur par minute
    alert_rule_test:
      - eval_time: 3m
        alertname: MemoIndisponible
        exp_alerts:
          - exp_labels: { severity: critique, job: memo, instance: "memo:8080" }
            exp_annotations: { summary: "…" }
```

Un bon jeu de tests vérifie aussi le cas **inverse** : quand les notes augmentent, `MemoNotesDisparues` ne doit **pas** se déclencher (`exp_alerts: []`). Une alerte qui sonne pour rien finit ignorée.
