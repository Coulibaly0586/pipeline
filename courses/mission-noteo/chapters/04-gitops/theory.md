## « Plus rien à la main »

C'est la deuxième contrainte de Camille, et la plus structurante : une fois la migration faite, **Git décrit ce qui tourne**. Une modification passe par un commit, relu, daté, réversible ; Argo CD l'applique, et remet en place tout ce qui s'en écarte.

```
depot/ (Git)  ──push──►  serveur Git interne  ◄──lit──  Argo CD  ──applique──►  namespace noteo
```

## L'outillage de l'équipe plateforme

Notéo a un **serveur Git interne**, en SSH : l'équipe plateforme fournit le script qui le lance (le même principe que dans le cours GitOps). Tu n'as pas à le réinventer : en entreprise, on réutilise l'outillage existant, on ne construit pas le sien dans son coin.

## Passer la main proprement

L'installation de recette (`helm install` au jalon 3) et Argo CD ne doivent pas se disputer les mêmes ressources. Dans l'ordre :

1. le dépôt est poussé, avec le chart **validé en recette** ;
2. l'installation manuelle est **retirée** (`helm uninstall`) : il n'y a encore aucune note, rien à perdre ;
3. Argo CD déploie le chart depuis Git, **automatiquement**, avec `prune` (ce qui disparaît de Git disparaît du cluster) et `selfHeal` (une modification à la main est annulée) ;
4. la définition de l'Application elle-même est **commitée** dans le dépôt : elle aussi se relit et se versionne.

> ⚠️ `helm uninstall` supprime aussi le volume de recette. C'est sans conséquence ici, parce qu'on l'a fait **avant** de migrer les notes : l'ordre des étapes est une décision, pas un hasard.
