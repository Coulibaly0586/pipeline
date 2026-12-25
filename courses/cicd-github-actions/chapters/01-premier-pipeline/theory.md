## L'intégration continue

À chaque `git push`, une machine neuve récupère le code, l'installe et lance les tests. Si quelque chose casse, l'équipe le sait **en quelques minutes**, sur le commit fautif, et pas trois semaines plus tard au moment de livrer.

| Pratique | Ce qu'elle automatise |
|---|---|
| **CI** (intégration continue) | lint, tests, build à chaque push et pull request |
| **CD** (livraison continue) | publier un artefact prêt à déployer (une image, une release) |
| **CD** (déploiement continu) | mettre en production automatiquement |

## Le vocabulaire de GitHub Actions

```
workflow (.github/workflows/ci.yml)
└── déclenché par des événements : on: push, pull_request, tags, planning…
    └── jobs : tournent en parallèle, chacun sur une machine neuve (runs-on)
        └── steps : des commandes (run:) ou des actions réutilisables (uses:)
```

- Une **action** est une brique publiée (`actions/checkout`, `actions/setup-python`) : on l'appelle avec `uses:` et on la paramètre avec `with:`.
- Les **runners** hébergés par GitHub (`ubuntu-latest`) sont jetables : rien ne survit d'un job à l'autre.
- Un job **échoue** dès qu'une commande renvoie un code non nul : c'est tout le principe.

## Valider avant de pousser

Une faute de frappe dans un workflow ne se découvre, sinon, qu'après le push. **actionlint** vérifie la syntaxe, les expressions `${{ }}`, les entrées des actions et même le shell des `run:`. Il tourne en local et en CI.

> 💡 Les dépôts **publics** ont des minutes de GitHub Actions gratuites et illimitées sur les runners standard : idéal pour apprendre.
