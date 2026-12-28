## Le métier

Le **SRE** (*Site Reliability Engineering*, né chez Google) traite l'exploitation comme un problème d'ingénierie : la fiabilité se **mesure** (SLO, budget d'erreur, vus dans le cours Observabilité), se **défend** (alertes, astreinte, incidents) et s'**améliore** (post-mortems, automatisation, pannes provoquées). Ce cours couvre la deuxième et la troisième partie.

## L'astreinte

Quelqu'un est **d'astreinte** (*on-call*) : joignable à toute heure, il répond aux alertes graves. C'est un poste exigeant, qui ne tient dans la durée que si :

- **chaque** alerte qui réveille demande vraiment une action humaine, **maintenant** ;
- le reste attend le matin, dans un ticket ;
- l'astreinte tourne (une semaine sur quatre, pas plus) et se transmet (*handover*).

Une astreinte qui sonne pour rien finit ignorée : c'est la **fatigue d'alerte**, et c'est ainsi qu'on rate la vraie panne.

## La gravité

| Gravité | Exemple | Où | Quand |
|---|---|---|---|
| **critique** | Mémo renvoie des erreurs, ou ne répond plus | l'astreinte (téléphone, bipeur) | tout de suite, de jour comme de nuit |
| **avertissement** | Mémo est lent, le disque se remplit | un ticket, un canal d'équipe | aux heures de bureau |

La règle d'or : on alerte sur ce que **voient les utilisateurs** (erreurs, lenteur, indisponibilité), pas sur chaque symptôme interne (CPU à 80 %).

## La chaîne

```
Mémo ──/metrics──► Prometheus ──règles (alertes.yml)──► Alertmanager ──routage──► astreinte  (critique)
                                                                     └──────────► tickets    (avertissement)
```

- **Prometheus** évalue les règles ; une alerte passe `pending` (condition vraie), puis `firing` après la durée `for`.
- **Alertmanager** reçoit les alertes, les **regroupe**, les **route** selon leurs labels, et notifie (e-mail, Slack, PagerDuty, webhook…). Il prévient aussi quand l'alerte est **résolue**.

Dans ce lab, un petit **bipeur** (un service web) reçoit les notifications d'Alertmanager sur deux canaux, `/astreinte` et `/tickets`, et les range dans `bipeur/notifications.jsonl`. C'est lui qui sonne.

> 💡 Les durées sont courtes dans ce lab (évaluation toutes les 5 secondes, `for: 30s`) pour voir les alertes vite. En production : plutôt `for: 5m`, sur des fenêtres plus longues.
