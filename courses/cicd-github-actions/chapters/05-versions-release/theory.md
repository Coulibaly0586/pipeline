## SemVer

**MAJEUR.MINEUR.CORRECTIF** : `2.4.1`.

| Changement | Exemple |
|---|---|
| **correctif** : un bug corrigé, rien ne casse | 1.0.0 → 1.0.1 |
| **mineur** : une fonctionnalité, compatible | 1.0.1 → 1.1.0 |
| **majeur** : un changement qui casse les utilisateurs | 1.1.0 → 2.0.0 |

Une version est marquée par un **tag Git** annoté : `git tag -a v1.0.0 -m "…"`, puis `git push origin v1.0.0`.

## Un pipeline, plusieurs déclencheurs

```yaml
on:
  push:
    branches: [main]
    tags: ["v*"]
```

Sur un tag, `metadata-action` produit l'étiquette d'image `1.0.0` (règle `semver`), et le job `release` ne tourne que dans ce cas :

```yaml
if: startsWith(github.ref, 'refs/tags/v')
```

## Les environnements

Un **environnement** GitHub (`production`) ajoute des garde-fous à un job : **approbation manuelle** par des personnes désignées, délai d'attente, branches et tags autorisés, secrets propres à l'environnement. Le job attend, en pause, que quelqu'un clique sur *Approve*.

> 💡 C'est la différence entre **livraison** continue (tout est prêt, un humain décide) et **déploiement** continu (personne n'intervient). La plupart des équipes commencent par la livraison.

## La release

`gh release create v1.0.0 --generate-notes` publie une page de version avec les notes générées depuis les pull requests et les commits : le journal des changements s'écrit tout seul.
