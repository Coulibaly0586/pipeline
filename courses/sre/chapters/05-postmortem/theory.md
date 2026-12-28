## Sans reproche

Après un incident, on écrit un **post-mortem** : ce qui s'est passé, pourquoi, et ce qu'on change pour que ça ne se reproduise pas. Il est **sans reproche** (*blameless*) :

- on part du principe que chacun a agi au mieux, avec ce qu'il savait **à ce moment-là** ;
- « Malik a lancé la mauvaise commande » n'est pas une cause : **pourquoi** cette commande était-elle si facile à lancer par erreur, sans garde-fou ?
- une équipe qui cherche des coupables apprend à **cacher** ses erreurs ; une équipe qui cherche des causes apprend à les **éviter**.

## Le plan

| Section | Contenu |
|---|---|
| **Résumé** | trois phrases : quoi, combien de temps, quel impact |
| **Impact** | la durée, les utilisateurs touchés, les requêtes en erreur, la part du **budget d'erreur** consommée |
| **Chronologie** | reprise du journal de l'incident (chapitre 4) |
| **Cause racine** | les **cinq pourquoi** |
| **Ce qui a bien marché** | à garder : l'alerte a sonné vite, la fiche était juste… |
| **Ce qui a moins bien marché** | sans nommer personne |
| **Actions** | chacune avec une **personne responsable** et une **échéance** |

## Les cinq pourquoi

On repose « pourquoi ? » jusqu'à atteindre une cause sur laquelle on peut **agir** :

```
Mémo renvoyait des erreurs.             Pourquoi ?
Le mode chaos était actif en production.     Pourquoi ?
Il a été activé pour un test, et jamais désactivé.     Pourquoi ?
Rien ne signale qu'il est actif.        Pourquoi ?
Le mode chaos n'a ni durée limite, ni alerte, ni métrique.
→ Actions : une durée maximale au mode chaos, et une alerte s'il reste actif plus de 10 minutes.
```

## Des actions qui servent

| Mauvaise action | Bonne action |
|---|---|
| « Faire plus attention » | « Le mode chaos s'arrête seul au bout de 15 minutes » (Camille, 15/01) |
| « Améliorer la supervision » | « Une alerte MemoChaosActif, gravité avertissement » (Malik, 10/01) |

Une action sans responsable ni date ne sera jamais faite. On les suit comme des tickets, et le post-mortem est **relu** en équipe.

## Le budget d'erreur

Avec un objectif de 99,5 % de requêtes réussies sur 30 jours (cours Observabilité), le budget est de 0,5 % des requêtes. Si Mémo sert 100 000 requêtes par mois, le budget est de **500** requêtes en erreur : un incident qui en a coûté 150 a consommé **30 %** du budget du mois.
