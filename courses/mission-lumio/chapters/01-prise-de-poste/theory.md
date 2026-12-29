## Prendre une astreinte

Le premier jour d'une astreinte, on ne corrige rien : on **regarde**. Qu'est-ce qui tourne, où sont les données, comment on déploie, et surtout : **comment saurai-je qu'il y a un problème ?**

Chez Lumio, la réponse est aujourd'hui « quand un client appelle ». C'est la situation de départ la plus courante, et la première chose à changer.

## Voir avant d'agir

Mémo expose déjà ses métriques sur `/metrics` (le cours Observabilité) : il suffit que quelqu'un les collecte. Deux séries comptent dès le premier jour :

| Série | Ce qu'elle dit |
|---|---|
| `up{job="memo"}` | Prometheus arrive-t-il à joindre Mémo ? (1 ou 0) |
| `memo_notes` | le nombre de notes enregistrées : **les données des clients** |

La seconde est moins classique, et c'est elle qui fera la différence cette semaine. Surveiller la disponibilité ne suffit pas : un service peut répondre parfaitement… avec de mauvaises données.

## Ce que l'on expose

Prometheus n'a pas besoin d'être joignable depuis l'extérieur : son port se publie sur `127.0.0.1` seulement, comme celui de Mémo. Une interface d'administration ouverte à tous est un classique des audits de sécurité.

## Comment on s'y prend

1. démarrer l'existant **tel qu'il est** (son `compose.yaml`, son `.env`, sa version) ;
2. ajouter Prometheus **au même projet Compose** : il joint Mémo par son nom de service, `memo:8080` ;
3. vérifier dans Prometheus que les chiffres sont **les vrais** : le nombre de notes vu par Prometheus est celui que renvoie l'API.
