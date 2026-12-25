## Un script robuste

Un script d'exploitation tourne **sans personne pour le surveiller** : il doit s'arrêter à la première erreur plutôt que continuer à l'aveugle.

```bash
#!/usr/bin/env bash
set -euo pipefail
```

| Option | Effet |
|---|---|
| `-e` | arrêt dès qu'une commande échoue |
| `-u` | erreur si une variable n'existe pas (une faute de frappe ne devient pas une chaîne vide) |
| `-o pipefail` | un pipe échoue si **une** de ses commandes échoue, pas seulement la dernière |

Les autres règles d'or :

- **toujours des guillemets** autour des variables : `"$dossier"`, sinon un nom avec un espace devient deux arguments ;
- `${VAR:-defaut}` pour une valeur par défaut ;
- des messages clairs, et un code de sortie non nul en cas d'échec.

> ⚠️ Le classique : `rm -rf "$dossier/"*` sans `set -u`, avec `dossier` vide par erreur, devient `rm -rf /*`.

## ShellCheck

**ShellCheck** analyse un script et signale les erreurs classiques (guillemets oubliés, `ls` analysé, test mal écrit), avec un code et une explication (`SC2086`, etc.). Il s'intègre aux éditeurs et à la CI : un script qui ne passe pas ShellCheck ne part pas en production.

## Planifier : cron ou timer systemd ?

| | cron | timer systemd |
|---|---|---|
| Syntaxe | `0 3 * * *` | `OnCalendar=*-*-* 03:00:00` |
| Journaux | à rediriger soi-même | dans journald, comme un service |
| Machine éteinte à l'heure prévue | tâche perdue | `Persistent=true` : rattrapée au démarrage |
| Éviter que tous les serveurs démarrent en même temps | non | `RandomizedDelaySec=` |

Un timer déclenche un **service** de même nom (`memo-sauvegarde.timer` → `memo-sauvegarde.service`), de type `oneshot`.

## Une sauvegarde qui n'a jamais été restaurée n'existe pas

On teste la **restauration**, régulièrement. Et on garde une rotation : les N dernières archives, pas une seule (une sauvegarde corrompue écrase sinon la bonne).
