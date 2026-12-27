## La demande

Les métriques de Mémo disent ce qui se passe **dedans**. Mais si le réseau, un proxy ou un certificat casse, Mémo peut aller bien et l'utilisateur ne rien voir. L'équipe veut donc des **sondes de l'extérieur** (*synthetic monitoring*) : un outil qui appelle les services comme un utilisateur, et dit s'ils répondent, en combien de temps.

L'outil standard de Prometheus pour ça est le **blackbox exporter** (`prom/blackbox-exporter:v0.30.0`). Il ne surveille rien tout seul : c'est Prometheus qui lui demande « sonde cette adresse », à chaque collecte, et récupère des métriques comme :

| Métrique | Sens |
|---|---|
| `probe_success` | 1 si la sonde a réussi, 0 sinon |
| `probe_duration_seconds` | durée de la sonde |
| `probe_http_status_code` | le code HTTP reçu |

Le cours ne l'a pas montré : c'est le cœur du projet. Cherche dans sa documentation (le README du dépôt `prometheus/blackbox_exporter`) comment le configurer, et surtout **comment Prometheus lui passe la cible à sonder** (les *relabel_configs* de l'exemple).

## Les règles du jeu

- Les vérifications regardent le **résultat** : Prometheus, Alertmanager, Mailpit, Grafana.
- Tout est **en code** dans `~/memo-obs` : Compose, configuration de Prometheus et du blackbox exporter, règles et leurs tests, tableau de bord.
- Le reste de la stack doit continuer à fonctionner comme avant.

| Exigence | Chapitre |
|---|---|
| service Compose, job Prometheus, labels | 1 |
| PromQL | 2 |
| tableau de bord provisionné | 3 |
| règle d'alerte, Alertmanager, Mailpit | 5 |
| tests de règles (`promtool test rules`) | 6 |

> 💡 Pour un portfolio : une capture du tableau de bord pendant une panne (Mémo arrêté, sonde rouge), et l'e-mail d'alerte reçu, racontent tout le projet en deux images.
