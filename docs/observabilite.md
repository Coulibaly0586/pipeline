# Observabilité

Trois questions, trois outils :

| Question | Outil |
|---|---|
| L'API va-t-elle bien ? Est-elle lente ? | **métriques** Prometheus, tableau de bord Grafana |
| Que s'est-il passé pour cette requête ? | **logs** structurés, avec un identifiant de requête |
| Les élèves bloquent-ils quelque part ? | **métriques métier** et page **Avis des élèves** |

## En local

```bash
docker compose --profile observabilite up -d
```

- Prometheus : <http://localhost:9090> (onglet *Status > Targets* : `pipeline-api` doit être `UP`)
- Grafana : <http://localhost:3001>, tableau de bord « Pipeline : API et apprentissage », en lecture sans compte

## Les métriques (`/metrics`)

L'API publie ses métriques au format Prometheus sur `/metrics`. Elle n'est **jamais exposée sur Internet** : en production, seul le frontend passe par Traefik, et Prometheus lit l'API sur le réseau interne.

| Métrique | Labels | Sert à |
|---|---|---|
| `pipeline_http_requests_total` | `method`, `route`, `status` | trafic, taux d'erreur 5xx |
| `pipeline_http_request_duration_seconds` | `method`, `route` | latence (p95 par route) |
| `pipeline_step_checks_total` | `course`, `chapter`, `result` | étapes validées ou refusées par `pipeline check` |
| `pipeline_quiz_attempts_total` | `course`, `chapter`, `outcome` | quiz soumis ou abandonnés |
| `pipeline_quiz_score_ratio` | `course` | score moyen aux quiz |
| `pipeline_exam_attempts_total` | `course`, `format`, `outcome` | examens blancs réussis, échoués, abandonnés |
| `pipeline_logins_total` | `method` | connexions |
| `pipeline_feedback_total` | `course`, `helpful` | avis sur les chapitres |

> ⚠️ Le label `route` contient le **modèle** de la route (`/api/courses/{course_id}`), jamais l'URL réelle : sinon chaque identifiant créerait une nouvelle série, et Prometheus saturerait. Pour la même raison, aucun label ne contient d'identifiant d'élève.

## Les logs

Une ligne par requête : en JSON en production (`LOG_FORMAT=json`), en texte lisible en dev (`LOG_FORMAT=text`).

```json
{"ts": "2026-12-25T17:44:45.120Z", "level": "info", "logger": "pipeline", "msg": "requête",
 "request_id": "demo-1", "method": "GET", "route": "/api/courses/{course_id}", "status": 200, "duration_ms": 11.3}
```

L'identifiant de requête est repris de l'en-tête `X-Request-ID` s'il existe, sinon créé, et **renvoyé dans la réponse** : un élève qui signale une erreur peut donner cet identifiant, et on retrouve la ligne exacte.

```bash
docker compose logs backend | grep demo-1
```

## Le tableau de bord Grafana

Il est **du code** : `observability/grafana/build_dashboard.py` génère `dashboards/pipeline.json`, que Grafana charge au démarrage (provisioning). Pour le modifier :

```bash
python observability/grafana/build_dashboard.py   # puis commiter le JSON
```

La CI vérifie que le JSON correspond bien au script, et valide la configuration Prometheus avec `promtool`.

## Les alertes

Prometheus évalue des règles (`observability/alerts.yml`) ; Alertmanager envoie un e-mail quand l'une se déclenche, puis quand elle est résolue. Une alerte qui dure est rappelée toutes les 4 h.

| Alerte | Se déclenche quand | Gravité |
|---|---|---|
| `ApiInjoignable` | l'API ne répond plus depuis 2 min | critique |
| `ErreursServeur` | plus de 5 % de réponses 5xx pendant 5 min (avec un trafic suffisant) | critique |
| `ApiLente` | 95 % des requêtes au-dessus d'une seconde pendant 10 min | attention |
| `DisquePresquePlein` | moins de 10 % de place sur un disque de plus de 1 Go | critique |
| `MemoireFaible` | moins de 10 % de mémoire disponible pendant 10 min | attention |
| `ExportateurServeurAbsent` | node-exporter ne répond plus (plus de surveillance du disque) | attention |
| `SauvegardeEnRetard` | dernière sauvegarde réussie il y a plus de 26 h | critique |
| `SauvegardeJamaisFaite` | aucune sauvegarde n'a jamais réussi (depuis 1 h) | critique |
| `CopieDistanteEnRetard` | copie hors du serveur en retard de plus de 3 h | attention |

- **node-exporter** fournit le disque et la mémoire du serveur. Il lit aussi les fichiers `.prom` écrits par le service `backup` : c'est ainsi que Prometheus connaît l'âge de la dernière sauvegarde.
- **Tests** : `observability/alerts.test.yml` simule des pannes et vérifie quelles alertes partent (et lesquelles ne partent pas), avec `promtool test rules`. La CI vérifie aussi la configuration produite pour Alertmanager.
- **En local** : `docker compose --profile observabilite up -d`, puis les alertes sur http://localhost:9090/alerts et http://localhost:9093. Sans `ALERT_EMAIL_TO`, rien n'est envoyé.

## Les avis des élèves (`/admin/avis`)

Les réponses à « Ce chapitre t'a aidé ? », les chapitres les moins utiles en tête, avec les commentaires. Réservé aux admins (voir [le backoffice](backoffice.md) : `ADMIN_GITHUB_IDS` ou `ADMIN_LOGINS`) ; pour tout autre compte, la page répond 404.

## En production

Dans `/opt/pipeline/.env` :

```bash
ADMIN_GITHUB_IDS=12345678         # ton identifiant : gh api users/<login> --jq .id
COMPOSE_PROFILES=observabilite
GRAFANA_ADMIN_PASSWORD=...        # openssl rand -base64 24
ALERT_EMAIL_TO=toi@exemple.fr     # destinataire des alertes
SMTP_SMARTHOST=smtp.gmail.com:587
SMTP_FROM=toi@gmail.com
SMTP_USERNAME=toi@gmail.com
SMTP_PASSWORD=...                 # Gmail : un « mot de passe d'application », pas ton mot de passe
```

Tester l'envoi : arrêter l'API (`docker compose -f docker-compose.prod.yml stop backend`) ; l'e-mail arrive après 2 à 3 minutes, puis « Résolu » au redémarrage.

Grafana est alors publié sur `https://grafana.<DOMAIN>` (prévoir l'enregistrement DNS), derrière son mot de passe. Sans `GRAFANA_ADMIN_PASSWORD`, le conteneur Grafana refuse de démarrer, plutôt que d'ouvrir un compte `admin` / `admin`.
