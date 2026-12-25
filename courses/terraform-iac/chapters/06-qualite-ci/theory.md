## Les contrôles

| Outil | Ce qu'il vérifie |
|---|---|
| `terraform fmt -check -recursive` | la mise en forme (un style unique, des diffs lisibles) |
| `terraform validate` | la syntaxe et la cohérence (références, types) |
| **TFLint** | les bonnes pratiques : versions déclarées, variables inutilisées, erreurs propres à chaque cloud (avec ses plugins) |
| **Trivy** / Checkov | la sécurité : buckets publics, chiffrement absent, ports ouverts (chapitre 5 du cours DevSecOps) |

## Terraform dans un pipeline

Le schéma classique, sur GitHub Actions comme ailleurs :

1. à chaque **pull request** : `fmt`, `validate`, `tflint`, puis `terraform plan`, dont le résultat est **publié en commentaire** : les relecteurs voient exactement ce qui va changer ;
2. après **fusion sur main** : `terraform apply` du plan relu, souvent derrière un **environnement protégé** (cours CI/CD, chapitre 5).

Les identifiants (backend, cloud) viennent des **secrets** du pipeline, ou mieux, d'une fédération **OIDC** : pas de clé longue durée stockée nulle part.

> 💡 Le même script de vérification tourne sur le poste et en CI : un développeur reproduit l'échec du pipeline en une commande, comme pour la sécurité dans le cours DevSecOps.
