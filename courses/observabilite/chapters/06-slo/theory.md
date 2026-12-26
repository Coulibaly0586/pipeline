## SLI, SLO, SLA

| | Définition | Pour Mémo |
|---|---|---|
| **SLI** (indicateur) | une mesure de la qualité vue par l'utilisateur | part des requêtes réussies (non 5xx) |
| **SLO** (objectif) | la cible qu'on se fixe sur une période | 99 % de requêtes réussies sur 30 jours |
| **SLA** (accord) | un engagement contractuel, avec des pénalités | (on ne promet jamais plus que son SLO) |

## Le budget d'erreur

Viser 100 % est impossible et paralysant. Avec un SLO de 99 %, on **s'autorise** 1 % d'échecs : c'est le **budget d'erreur**. Sur 1 million de requêtes par mois, 10 000 peuvent échouer.

- Budget presque intact : on peut livrer vite, prendre des risques.
- Budget épuisé : priorité à la fiabilité, on gèle les nouveautés risquées.

Le budget transforme un débat d'opinions (« on livre ou pas ? ») en décision chiffrée.

## Alerter sur le burn rate

Une alerte « 1 % d'erreurs » est soit trop bavarde, soit trop lente. On mesure plutôt la **vitesse de consommation** du budget (*burn rate*) : un burn rate de 1 épuise le budget en exactement 30 jours ; de **14,4**, en 2 jours.

| Fenêtres | Seuil | Sens | Action |
|---|---|---|---|
| 5 min **et** 1 h | burn rate > 14,4 | 2 % du budget brûlé en 1 h | page immédiate |
| 30 min **et** 6 h | burn rate > 6 | 5 % du budget brûlé en 6 h | ticket |

La fenêtre **longue** confirme que le problème est réel et significatif ; la fenêtre **courte** fait que l'alerte s'arrête vite une fois le problème réglé. C'est la méthode du *SRE Workbook* de Google.

## Tester ses alertes

Une alerte jamais déclenchée est peut-être fausse. `promtool test rules` rejoue des séries simulées et vérifie quelles alertes partent, **et lesquelles ne partent pas**. Ces tests tournent en CI, comme ceux de la plateforme Pipeline (`observability/alerts.test.yml`).
