## Sélectionner

```promql
memo_http_requests_total                                  # toutes les séries de ce nom
memo_http_requests_total{route="/notes"}                  # filtrer par label
memo_http_requests_total{route="/notes", code=~"5.."}     # =~ : expression régulière
memo_http_requests_total[5m]                              # les valeurs des 5 dernières minutes
```

## Un compteur se lit en taux

Un compteur vaut « 1027 depuis le démarrage » : ça ne dit rien. Ce qui compte, c'est **combien par seconde** :

```promql
rate(memo_http_requests_total[5m])                        # requêtes par seconde, moyenne sur 5 min
sum by (route) (rate(memo_http_requests_total[5m]))       # additionner par route
```

`rate()` gère les redémarrages (le compteur repart à 0). La fenêtre (`[5m]`) doit couvrir au moins **4 collectes** : trop courte, la courbe devient vide ou chaotique.

## Les requêtes à connaître

| Question | PromQL |
|---|---|
| Trafic par route | `sum by (route) (rate(memo_http_requests_total[5m]))` |
| Part des erreurs | `sum(rate(memo_http_requests_total{code=~"5.."}[5m])) / sum(rate(memo_http_requests_total[5m]))` |
| Latence p95 | `histogram_quantile(0.95, sum by (le) (rate(memo_http_request_duration_seconds_bucket[5m])))` |
| Depuis quand tourne-t-il ? | `time() - process_start_time_seconds` |

Le **p95** se lit : « 95 % des requêtes sont plus rapides que cette valeur ». La moyenne cache les requêtes lentes ; un percentile les montre.

## Les règles d'enregistrement

Une requête utilisée par plusieurs tableaux de bord et alertes est calculée à chaque affichage. Une **règle d'enregistrement** la calcule une fois par évaluation et l'enregistre comme une nouvelle série, nommée par convention `niveau:métrique:opération`. Les tableaux de bord et les alertes deviennent plus rapides et plus lisibles.
