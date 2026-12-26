---
title: Passer ansible-lint
points: 35
checks:
  - name: "ansible-lint 26.11.1 est installé"
    run: |-
      ansible-lint --version | head -n 1
    expect:
      contains: "ansible-lint 26.11.1"
  - name: "Le projet passe ansible-lint sans aucune erreur"
    run: |-
      ansible-lint --offline -q 2>&1; echo "code=$?"
    expect:
      contains: "code=0"
hints:
  - "ansible-lint -v explique chaque règle, avec un lien vers sa documentation."
  - "Un fichier exclu de la vérification se déclare dans .ansible-lint (exclude_paths)."
---

Installe ansible-lint, lui aussi en version fixe :

```bash
pipx install --force ansible-lint==26.11.1
ansible-lint --version
```

Le dossier `lab/` contient le Dockerfile des serveurs de test : rien à vérifier pour ansible-lint. Déclare-le dans `.ansible-lint`, à la racine du projet :

```yaml
exclude_paths:
  - lab/
```

Lance la vérification :

```bash
ansible-lint
```

Si tu as suivi le cours à la lettre, il ne trouve rien : chaque tâche a un nom, un module au nom complet, des droits explicites, et chaque `command` un `changed_when`. Sinon, lis chaque règle signalée (`ansible-lint -v`), corrige, et relance jusqu'à zéro erreur.

> 💡 `--offline` évite de télécharger des collections pendant la vérification : pratique en CI.
