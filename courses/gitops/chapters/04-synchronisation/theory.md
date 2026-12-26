## La synchronisation automatique

```yaml
  syncPolicy:
    automated:
      prune: true       # supprimer du cluster ce qui a disparu de Git
      selfHeal: true    # annuler toute modification faite à la main dans le cluster
```

| Réglage | Sans | Avec |
|---|---|---|
| `automated` | Argo CD signale l'écart, on clique sur *Sync* | un commit poussé est déployé tout seul |
| `prune` | une ressource retirée de Git reste dans le cluster (orpheline) | elle est supprimée |
| `selfHeal` | un `kubectl edit` en production reste en place, invisible dans Git | il est annulé en quelques secondes |

## Quand Argo CD voit-il un commit ?

Par défaut, il interroge le dépôt **toutes les 3 minutes**. Pour aller plus vite : un **webhook** du dépôt (GitHub prévient Argo CD à chaque push), ou une actualisation à la demande (bouton *Refresh*, ou l'annotation `argocd.argoproj.io/refresh`).

## La dérive

La **dérive** (*drift*) est l'écart entre l'état voulu (Git) et l'état réel (le cluster) : un `kubectl scale` de dépannage oublié, une modification faite dans l'urgence. Sans GitOps, elle s'accumule et personne ne sait plus ce qui tourne vraiment. Avec `selfHeal`, elle ne peut pas survivre : **la seule façon de changer la production, c'est un commit**, donc une trace, une relecture, un retour arrière possible.

> ⚠️ En incident, `selfHeal` annule aussi ton correctif manuel. On corrige par un commit, ou on suspend temporairement la synchronisation automatique, en le notant.
