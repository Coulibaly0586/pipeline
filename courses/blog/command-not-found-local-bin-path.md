---
title: "« command not found » juste après avoir installé l'outil"
date: 2026-12-30
type: erreur
resume: "L'outil est téléchargé, exécutable, à sa place dans ~/.local/bin, et le shell ne le trouve pas. Ce dossier n'est dans le PATH que s'il existait à la connexion."
cours: linux-essentiels
chapitre: 01-shell-arborescence
tags: [linux, path, bash, installation]
auteur: Seydou Coulibaly
symptome: "pipeline: command not found"
---

## Le symptôme

On suit une consigne d'installation classique :

```bash
mkdir -p ~/.local/bin
curl -fsSL https://exemple.org/outil -o ~/.local/bin/pipeline
chmod +x ~/.local/bin/pipeline
pipeline --help
```

```
pipeline: command not found
```

Pourtant `ls -l ~/.local/bin/pipeline` montre bien le fichier, exécutable, et `~/.local/bin/pipeline --help` marche.

## La cause

Le shell ne cherche une commande que dans les dossiers du `PATH`. Sur Ubuntu et Debian, `~/.profile` ajoute `~/.local/bin` au `PATH`… **à la connexion**, et **seulement si le dossier existe déjà**. Le `mkdir -p` vient de le créer : la session en cours ne le connaît pas.

```bash
echo "$PATH" | tr ':' '\n'      # ~/.local/bin n'y est pas
```

Après un premier échec, bash garde aussi en mémoire que la commande est introuvable : même une fois le `PATH` corrigé, il peut falloir `hash -r`.

## La solution

Ajouter le dossier au `PATH` tout de suite, et pour les prochains terminaux (une seule fois) :

```bash
export PATH="$HOME/.local/bin:$PATH"
grep -qs '.local/bin' ~/.bashrc || echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
hash -r
command -v pipeline           # /home/<toi>/.local/bin/pipeline
```

## Pour éviter que ça revienne

- Une consigne d'installation dans `~/.local/bin` se termine par l'ajout au `PATH`, puis par `outil --help` : on voit tout de suite si c'est réglé.
- `command -v outil` dit **quel** fichier le shell va lancer (et s'il en trouve un) : plus fiable que `which`.
- Un dossier qui n'est pas dans le `PATH` se lance toujours par son chemin : `~/.local/bin/pipeline`, ou `./script.sh` dans le dossier courant.
