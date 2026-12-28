## L'ingénierie du chaos

Attendre la panne pour savoir si on y résiste, c'est apprendre au pire moment. L'**ingénierie du chaos** provoque des pannes **exprès**, à un moment choisi, avec une méthode d'expérience :

| Étape | Exemple |
|---|---|
| **hypothèse** | « si le processus de Mémo plante, Docker le redémarre en moins de 10 secondes, et aucune alerte ne sonne » |
| **méthode** | tuer le processus, mesurer le temps d'indisponibilité vu par un client |
| **résultat** | ce qu'on a mesuré, vraiment |
| **conclusion** | l'hypothèse tient-elle ? qu'est-ce qu'on change ? |

On commence petit (un processus, en recette), on garde un **bouton d'arrêt**, et on élargit à mesure que la confiance grandit (*game days*, puis en production, comme Netflix et son Chaos Monkey).

## Ce qu'un redémarrage cache

Docker redémarre un conteneur dont le processus s'arrête (`restart: unless-stopped`). C'est une bonne nouvelle… qui peut **masquer** un problème : un service qui plante dix fois par heure et redémarre en 3 secondes ne déclenche jamais `MemoInjoignable` (`for: 30s`), mais les utilisateurs voient des erreurs. D'où l'intérêt de regarder aussi le **nombre de redémarrages**.

## Tester l'astreinte elle-même

Une chaîne d'alerte peut casser **sans bruit** : Alertmanager arrêté, mauvaise URL de webhook, routage modifié par erreur. Deux garde-fous :

| Garde-fou | Principe |
|---|---|
| **alerte de test** | régulièrement (chaque semaine, à la relève d'astreinte), on injecte une fausse alerte critique et on vérifie qu'elle arrive |
| **veille** (*dead man's switch*, *Watchdog*) | une règle **toujours vraie** (`vector(1)`), envoyée en boucle vers un service extérieur ; c'est son **silence** qui donne l'alarme |

La veille ne réveille personne tant que tout va bien : elle part vers son propre canal, jamais vers l'astreinte.
