## Une panne, dix alertes

Quand Mémo tombe en erreur, il est souvent lent **aussi**. Sans précaution, la personne d'astreinte reçoit deux notifications pour **une** panne ; avec dix services, cinquante. Alertmanager a trois outils contre ce bruit.

| Outil | Ce qu'il fait | Exemple |
|---|---|---|
| **regroupement** (`group_by`, `group_wait`) | les alertes de même groupe, arrivées ensemble, partent en **une** notification | toutes les instances de Mémo en erreur |
| **inhibition** (`inhibit_rules`) | une alerte **source** active fait taire des alertes **cibles** | Mémo en erreur fait taire « Mémo est lent » |
| **silence** | fait taire les alertes qui correspondent, **pendant une durée**, posé à la main | une maintenance prévue de 30 minutes |

## L'inhibition

```yaml
inhibit_rules:
  - source_matchers: ['alertname="MemoErreurs"']    # quand ceci est actif…
    target_matchers: ['alertname="MemoLent"']       # … ceci ne notifie pas
```

L'alerte inhibée **existe toujours** (Alertmanager la montre, avec l'état `suppressed`) : on la retrouve en enquêtant, elle ne réveille simplement personne. Avec `equal: [instance]`, on n'inhibe que les alertes qui concernent **la même** instance.

## Le silence

Un silence est posé par une **personne**, pour une **durée**, avec une **raison** :

```
amtool silence add alertname=MemoInjoignable --duration=30m --author="Camille" --comment="Migration du serveur de Mémo"
```

Les trois champs comptent : la personne d'astreinte suivante doit savoir **qui** a fait taire quoi, **pourquoi**, et **jusqu'à quand**. Un silence sans fin, c'est une alerte supprimée en douce.

> ⚠️ Faire taire n'est pas réparer. Une alerte qu'on fait taire **souvent** est une alerte mal réglée : il faut corriger la règle (le seuil, la durée, la gravité), ou la supprimer.
