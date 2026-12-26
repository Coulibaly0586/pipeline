# Format d'un cours Pipeline

Les cours sont du **contenu as code** : des fichiers Markdown et YAML dans `courses/`, versionnés avec Git et validés par la CI. Aucune interface d'admin.

## Arborescence

```
courses/
└── docker-dca/                     ← identifiant du cours (dans l'URL)
    ├── course.yaml                 ← métadonnées + ordre des chapitres
    └── chapters/
        └── 13-multi-stage-build/   ← identifiant du chapitre (dans l'URL)
            ├── chapter.yaml        ← titre, numéro, durée, objectifs
            ├── theory.md           ← 🧠 l'essentiel (10 %) : court !
            ├── steps/              ← 🔧 la pratique (90 %), une étape par fichier
            │   ├── 01-xxx.md
            │   └── 02-yyy.md
            └── quiz.yaml           ← ✅ quiz noté (optionnel)
```

Les étapes sont triées par nom de fichier : préfixe `01-`, `02-`… Un chapitre de théorie pure peut n'avoir aucune étape, à condition d'avoir un quiz.

## `course.yaml`

```yaml
title: "Docker - préparation DCA"
description: "…"
level: intermédiaire          # débutant | intermédiaire | avancé
status: available             # available | soon (programme seul, rien de rédigé)
icon: container               # container | terminal | cluster | infra | shield | flow
fil_rouge: "Nourri - …"
workdir: "~/nourri"           # dossier où les vérifications s'exécutent
first_module: 0               # facultatif : numéro du premier module (1 par défaut)
codespaces: true              # facultatif : se suit dans GitHub Codespaces (voir plus bas)
codespaces_note: "…"          # facultatif : limite à connaître, affichée sous le bouton
modules:                      # dans l'ordre du programme
  - title: Images et Dockerfile
    description: "…"
    chapters:
      - soon: Le cache de build     # chapitre annoncé, pas encore rédigé
      - 13-multi-stage-build        # dossier de chapters/ (disponible)
```

Un cours `available` doit avoir au moins un chapitre rédigé. Un chapitre ne peut apparaître que dans un seul module.

`codespaces: true` affiche le bouton « Ouvrir dans Codespaces » sur la page du cours : l'élève obtient en un clic un terminal dans le navigateur, avec Docker et la CLI `pipeline` (configuration : `.devcontainer/lab/devcontainer.json`). Ne le mettre que si **tout** le cours y fonctionne : Codespaces n'a pas systemd et Docker y tourne dans un conteneur, donc ni les services (`systemctl`), ni la configuration du démon Docker (`/etc/docker/daemon.json`) ne sont possibles. Le test `test_cours_compatibles_codespaces` liste les cours concernés.

## `chapter.yaml`

```yaml
title: "Le multi-stage build"
number: 13
duration_minutes: 45
objectives:
  - "…"
```

## Une étape : `steps/NN-nom.md`

Un en-tête YAML (*front matter*) suivi de la consigne en Markdown :

```markdown
---
title: Construire l'image
points: 20
checks:
  - name: "L'image fait moins de 300 Mo"     # affiché à l'élève
    run: docker image inspect img --format '{{.Size}}'   # caché
    expect:
      lt: 300000000
hints:
  - "Premier indice, le plus vague"
  - "Deuxième indice, plus précis"
---

La consigne, avec des explications et des blocs de code.
```

### Critères `expect`

Ils sont tous combinés (ET). Sans `expect`, la valeur par défaut est `exit_code: 0`.

| Critère | Réussi si… |
|---|---|
| `exit_code: 0` | la commande se termine avec ce code |
| `equals: "1001"` | la sortie (sans espaces autour) vaut exactement ça |
| `contains: "server.js"` | la sortie contient ce texte |
| `not_contains: "npm ci"` | la sortie ne contient pas ce texte |
| `matches: "^v\\d+"` | la sortie correspond à l'expression régulière (Python) |
| `lt: 300000000` / `gt: 2` | la sortie est un nombre `<` / `>` à la valeur |

Les commandes sont exécutées avec `bash`, depuis le `workdir` du cours. Elles doivent **observer** sans rien modifier.

## `quiz.yaml`

```yaml
questions:
  - id: image-finale          # unique dans le chapitre
    type: single              # single (radio) | multiple (cases à cocher)
    points: 3
    question: "…"
    choices: ["A", "B", "C"]
    answer: [1]               # indices des bonnes réponses (0 = premier choix)
    explanation: "Affichée après la correction."
```

Une question vaut ses points uniquement si l'élève coche **exactement** les bonnes réponses.

## Vérifier son contenu

```bash
cd backend
python -m app.content.validate
```

La CI lance la même commande : un cours invalide ne peut pas être fusionné.

## Onglets dans les blocs de code

Des blocs consécutifs avec `tab="…"` sont regroupés en un seul bloc à onglets (une variante par système, par outil…) :

````markdown
```bash tab="Ubuntu"
sudo apt install docker-ce
```

```bash tab="macOS"
brew install --cask docker
```
````

## Encadrés

Une citation qui commence par `⚠️` devient une alerte, toute autre citation une note :

```markdown
> ⚠️ **Piège d'examen** : le cache accélère le build mais ne réduit pas la taille.
```

## Glossaire

`courses/glossaire.yaml` définit les termes. Dans les chapitres, la **première** apparition de chaque terme (ou d'un de ses `aliases`) est soulignée automatiquement, avec la définition en infobulle. Rien à écrire dans les chapitres.

```yaml
entries:
  - id: layer
    term: layer
    aliases: [layers]
    definition: "Couche de fichiers d'une image…"   # 280 caractères max
    see: docker-dca/11-layers-copy-on-write          # chapitre qui détaille la notion
```

La validation refuse un terme en double ou un renvoi `see` vers un chapitre inexistant.
