## Trois signaux, une enquête

Séparés, les trois signaux obligent à jongler entre trois outils et à recouper des horaires à la main. Reliés, ils racontent une seule histoire :

```
alerte (métrique) ──► tableau de bord ──► logs de la période ──► trace d'une requête ──► l'étape fautive
     « 5 % d'erreurs »        « depuis 14 h 02 »        « code 500 »          « span chaos »
```

Le fil qui relie tout est le **`trace_id`** :

- dans chaque **ligne de log** écrite pendant une requête (Mémo l'ajoute dès que les traces sont actives) ;
- dans la **trace** elle-même.

## Les liens dans Grafana

| Sens | Réglage de la source de données | Effet |
|---|---|---|
| log → trace | Loki : un **derived field** qui reconnaît `"trace_id": "…"` | un bouton « Tempo » sur chaque ligne de log |
| trace → logs | Tempo : **traces to logs**, vers la source Loki | un bouton « Logs » sur chaque span |

Ces réglages sont dans `sources.yml`, donc versionnés comme le reste : un collègue qui démarre la stack a les mêmes liens.

> 💡 Les métriques peuvent aussi pointer vers des traces : ce sont les **exemplars** (un `trace_id` attaché à un point d'histogramme). Ils demandent une bibliothèque de métriques qui les produise ; les métriques de Mémo, écrites à la main, n'en ont pas.

## La démarche d'enquête

1. **Détecter** : une alerte ou un tableau de bord (métriques).
2. **Délimiter** : quand, quelle route, quel code (métriques et logs).
3. **Localiser** : une requête précise, sa trace, l'étape qui échoue ou traîne (traces).
4. **Garder la preuve** : l'identifiant de trace dans le ticket ou le post-mortem.
