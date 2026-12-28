## La demande

L'équipe **stats** lance son service (une autre instance de Mémo observable). Elle prend sa propre astreinte : ses alertes ne doivent **jamais** réveiller l'astreinte de Mémo, et inversement.

| Exigence | Détail |
|---|---|
| le service | `stats` dans `compose.yaml`, construit depuis `./app`, `MEMO_VERSION=stats-1.0`, publié sur `127.0.0.1:8081` |
| la collecte | un job Prometheus `stats`, qui lit `stats:8080` |
| les alertes | `StatsInjoignable` et `StatsErreurs` (plus de 5 % d'erreurs), gravité **critique**, label **`equipe: stats`**, chacune avec `summary`, `description` et `runbook_url` |
| les fiches | `runbooks/stats-injoignable.md` et `runbooks/stats-erreurs.md`, avec les cinq sections du chapitre 3 |
| le routage | tout ce qui porte `equipe="stats"` part vers le canal **`stats`** du bipeur (`http://bipeur:9000/stats`), avec la résolution |
| l'exercice | une panne d'erreurs sur `stats` (son mode chaos), menée jusqu'à la résolution |
| le post-mortem | `incident/postmortem-stats.md`, avec les sept sections et la durée de l'alerte (à 2 minutes près) |

## Méthode

Les chapitres 1 (règles, routage), 3 (fiches), 4 (incident) et 5 (post-mortem) contiennent tout. Deux points d'attention :

- les métriques de `stats` portent les **mêmes noms** que celles de Mémo : filtre tes règles sur `job="stats"` (les règles de Mémo filtrent déjà sur `job="memo"`) ;
- les routes sont lues **dans l'ordre** : celle de l'équipe `stats` doit passer **avant** la route générale `severity="critique"`, sinon l'astreinte de Mémo serait réveillée.
