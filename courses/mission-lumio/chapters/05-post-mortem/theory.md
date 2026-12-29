## À quoi sert un post-mortem

Un incident coûte cher ; le post-mortem est ce qui le rentabilise. Il répond à trois questions : **que s'est-il passé, qu'est-ce que ça a coûté, et que change-t-on pour que ça ne recommence pas ?**

## Sans reproche

Un post-mortem **sans reproche** (*blameless*) part d'un principe simple : les gens ont agi raisonnablement avec ce qu'ils savaient. L'équipe de développement a suivi une bonne pratique (la norme FHS) ; c'est le **système** qui permettait qu'un changement d'image casse la production sans que personne ne le voie.

Chercher un coupable a un effet pervers : la prochaine fois, les gens cachent leurs erreurs, et l'équipe n'apprend plus rien.

## Les parties

| Partie | Contenu |
|---|---|
| **Résumé** | trois lignes : quoi, combien de temps, quel impact |
| **Chronologie** | les faits horodatés, repris de la **main courante** |
| **Impact** | des chiffres : durée, clients touchés, notes en danger, notes perdues |
| **Cause racine** | la chaîne des « pourquoi », jusqu'au système |
| **Ce qui a bien marché** | ce qu'on garde (l'alerte métier, par exemple) |
| **Actions** | concrètes, chacune avec un **porteur** et une **échéance** |

Une action sans porteur ni échéance (« améliorer les tests ») n'est pas une action : c'est un vœu.
