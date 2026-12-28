## Quand une alerte devient un incident

Une alerte qui se règle en deux minutes avec la fiche reste une alerte. Elle devient un **incident** quand l'impact dure, s'étend, ou que la fiche ne suffit pas. Alors on **déclare** l'incident : à partir de là, on travaille avec méthode, et à plusieurs.

## La gravité

| Niveau | Exemple | Réponse |
|---|---|---|
| **SEV1** | Mémo indisponible ou en erreur pour tous | tout le monde sur le pont, communication toutes les 30 min |
| **SEV2** | une fonction importante dégradée, une partie des utilisateurs | l'astreinte et l'équipe du service |
| **SEV3** | gêne mineure, contournement possible | un ticket prioritaire |

On peut **changer** la gravité en cours de route : mieux vaut déclarer trop haut et descendre, que l'inverse.

## Les rôles

| Rôle | Fait | Ne fait pas |
|---|---|---|
| **commandant** (*incident commander*) | coordonne, décide, répartit le travail, fixe les points d'étape | taper les commandes lui-même |
| **opérations** | diagnostique et agit sur le système | communiquer à l'extérieur |
| **communication** | informe les utilisateurs et la direction, à heures fixes | toucher au système |
| **scribe** | tient la **chronologie** : chaque fait, chaque décision, avec l'heure | interpréter |

Sur un petit incident, une personne cumule plusieurs rôles ; mais **le commandant ne disparaît pas dans le terminal** : quelqu'un doit garder la vue d'ensemble.

## La chronologie

Tenue **pendant** l'incident, pas reconstruite après : les heures, les observations, les hypothèses, les actions, et leur effet.

```
- 14:02 Alerte MemoErreurs reçue par l'astreinte (canal astreinte).
- 14:04 Incident déclaré, SEV1. Commandant : Camille. Scribe : Malik.
- 14:06 Hypothèse : changement récent. Le mode chaos est actif (taux d'erreur 0,5).
- 14:07 Action : mode chaos désactivé (runbook memo-erreurs, remédiation 1).
- 14:09 Taux d'erreur revenu à 0. Alerte résolue à 14:10.
```

C'est la matière première du post-mortem (chapitre 5).

## Communiquer

Un message d'état court, régulier, sans jargon : **ce qui ne marche pas**, **pour qui**, **ce qu'on fait**, et **quand** viendra la prochaine information. Même « rien de neuf » est une information.
