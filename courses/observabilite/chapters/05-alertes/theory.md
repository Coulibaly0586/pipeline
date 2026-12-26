## Qui fait quoi

```
Prometheus ──(règles d'alerte)──► Alertmanager ──► e-mail, Slack, téléphone…
  évalue : « la condition est-elle vraie ? »   regroupe, déduplique, route, rappelle
```

- Une **règle d'alerte** est une requête PromQL et une condition. Vraie, l'alerte passe **pending** ; vraie pendant toute la durée de `for:`, elle passe **firing** et part vers Alertmanager.
- **Alertmanager** décide de qui reçoit quoi, regroupe les alertes semblables, et envoie un message de **résolution** quand la condition redevient fausse.

## Une bonne alerte

| Principe | Exemple |
|---|---|
| Alerter sur les **symptômes** vus par l'utilisateur | « 5 % des requêtes échouent », plutôt que « CPU à 80 % » |
| Un délai `for:` pour ignorer les pics d'une seconde | `for: 5m` |
| Chaque alerte doit appeler une **action** | sinon, c'est du bruit : on la supprime |
| Un message qui dit quoi regarder | `description` avec la valeur, et le premier réflexe |

> ⚠️ Trop d'alertes tue l'alerte : une équipe qui reçoit cinquante notifications par jour finit par ne plus les lire, et rate la vraie panne. Mieux vaut trois alertes fiables que trente bruyantes.

## Éviter le bruit dans Alertmanager

| Réglage | Rôle |
|---|---|
| `group_by: [alertname]` | une seule notification pour toutes les alertes de même nom |
| `group_wait` | attendre un peu les alertes sœurs avant d'envoyer la première |
| `group_interval` | délai avant d'envoyer les nouveautés d'un groupe déjà notifié |
| `repeat_interval` | rappeler une alerte qui dure (toutes les 4 h, pas toutes les 5 min) |

Dans ce chapitre, les e-mails arrivent dans **Mailpit**, un faux serveur de messagerie qui les affiche dans une page web : idéal pour tester sans envoyer de vrais e-mails.
