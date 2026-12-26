## Pourquoi centraliser les logs

`docker compose logs memo` suffit sur une machine. Avec dix conteneurs sur trois serveurs, chercher « toutes les erreurs 500 de Mémo depuis 14 h » devient impossible à la main. On **centralise** : un agent lit les logs partout et les envoie à un stockage interrogeable.

```
conteneurs ──(sortie standard)──► Alloy ──► Loki ◄── Grafana
                                  agent      stockage   affichage
```

- **Grafana Alloy** découvre les conteneurs via le socket Docker, lit leur sortie et y ajoute des **labels** (le service Compose).
- **Loki** stocke les lignes, indexées seulement par leurs labels (pas par leur contenu) : beaucoup moins cher qu'Elasticsearch, mais il faut des labels bien choisis.

## Des logs structurés

Une ligne `GET /notes 500 12ms` se lit à l'œil ; une ligne JSON se **filtre** :

```json
{"ts": "…", "niveau": "erreur", "msg": "requête", "route": "/notes", "code": 500, "duree_ms": 12.4}
```

## LogQL

```logql
{service="memo"}                                  # toutes les lignes de Mémo (sélection par labels)
{service="memo"} |= "erreur"                      # contenant ce texte
{service="memo"} | json | code >= 500             # décoder le JSON, filtrer sur un champ
sum(count_over_time({service="memo"} | json | code >= 500 [5m]))   # une métrique tirée des logs
```

Comme pour les métriques, **pas de label à valeurs infinies** dans Loki : le service oui, l'identifiant de requête non (il reste dans la ligne, filtrable avec `| json`).

> ⚠️ Le socket Docker donne le contrôle total de la machine. On le monte **en lecture seule** pour l'agent, et seulement pour lui.
