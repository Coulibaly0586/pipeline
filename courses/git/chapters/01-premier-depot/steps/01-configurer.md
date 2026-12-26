---
title: Configurer Git
points: 20
checks:
  - name: "Ton nom est configuré"
    run: |-
      git config --global user.name
    expect:
      matches: "\\S"
  - name: "Ton e-mail est configuré"
    run: |-
      git config --global user.email
    expect:
      contains: "@"
  - name: "Les nouveaux dépôts démarrent sur la branche main"
    run: |-
      git config --global init.defaultBranch
    expect:
      equals: "main"
hints:
  - "git config --global écrit dans ~/.gitconfig : une seule fois par machine."
  - "Vérifie avec git config --global --list."
---

Chaque commit porte le nom et l'e-mail de son auteur. Configure-les **une fois par machine** :

```bash
git --version
git config --global user.name "Prénom Nom"
git config --global user.email "toi@exemple.fr"
git config --global init.defaultBranch main
git config --global --list
```

- Mets l'e-mail de ton compte GitHub : tes commits y seront reliés à ton profil.
- `init.defaultBranch main` : la branche principale s'appelle `main` (l'ancien nom, `master`, se croise encore dans de vieux dépôts).

Crée ensuite le dossier du projet, que la CLI `pipeline` vérifiera :

```bash
mkdir -p ~/memo-git
```
