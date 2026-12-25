## La fuite la plus courante

Des robots parcourent **en continu** les dépôts publics à la recherche de clés d'API, de jetons et de mots de passe. Un jeton publié par erreur est souvent exploité **en quelques minutes**. Et le supprimer au commit suivant ne sert à rien : il reste dans l'historique Git.

## Gitleaks

Gitleaks cherche des secrets grâce à des **règles** (expressions régulières, entropie) pour des centaines de formats : jetons GitHub, clés AWS, clés privées, chaînes de connexion…

| Commande | Ce qui est scanné |
|---|---|
| `gitleaks git .` | **tout l'historique** du dépôt |
| `gitleaks dir .` | les fichiers tels qu'ils sont, sans Git |
| `gitleaks git --pre-commit --staged .` | seulement ce qui va être commité |

`--redact` masque le secret dans les rapports : un rapport ne doit pas devenir une nouvelle fuite.

## Réagir à une fuite : l'ordre compte

1. **Révoquer** le secret, immédiatement, chez le fournisseur (GitHub, AWS…). C'est la seule action qui protège vraiment : le secret a pu être copié.
2. **Remplacer** par un nouveau secret, rangé hors du dépôt (variable d'environnement, gestionnaire de secrets).
3. **Documenter** : on enregistre l'empreinte du secret révoqué dans `.gitleaksignore`, avec la date. Le scan redevient vert et toute **nouvelle** fuite ressortira.
4. **Éventuellement**, réécrire l'historique (`git filter-repo`) : lourd (tout le monde doit recloner), et inutile si le secret est révoqué.

> ⚠️ Réécrire l'historique **sans** révoquer, c'est croire avoir réparé alors que le secret circule déjà.

## Prévenir : le hook pre-commit

Un **hook** Git est un script lancé automatiquement à une étape. `.git/hooks/pre-commit` s'exécute avant chaque commit : s'il échoue, le commit est refusé. C'est le contrôle le plus « à gauche » possible. La CI refait le même scan, car un hook local peut être contourné (`git commit --no-verify`).
