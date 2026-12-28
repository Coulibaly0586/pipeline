---
title: "« kill » introuvable dans un conteneur python:slim"
date: 2026-12-28
type: erreur
resume: "On veut arrêter le processus principal d'un conteneur pour tester son redémarrage, et Docker répond que kill n'existe pas. Les images minimales n'ont pas les outils qu'on croit universels."
cours: sre
chapitre: 06-resilience
tags: [docker, images, chaos]
auteur: Seydou Coulibaly
symptome: "OCI runtime exec failed: exec failed: unable to start container process: exec: \"kill\": executable file not found in $PATH"
---

## Le symptôme

Pour vérifier qu'un service redémarre seul après un plantage, on tue son processus principal :

```bash
docker compose exec memo kill 1
```

et Docker répond :

```
OCI runtime exec failed: exec failed: unable to start container process:
exec: "kill": executable file not found in $PATH
```

## La cause

`docker compose exec memo kill 1` lance le **programme** `/bin/kill`. Sur une Debian complète, il vient du paquet `procps`. Les images `-slim` (comme `python:3.13-slim`) ne l'installent pas : elles gardent le strict nécessaire pour faire tourner Python.

Pourtant `kill` « marche partout » dans un terminal : c'est aussi une **commande intégrée du shell**. Mais `docker exec` ne passe pas par un shell, il lance directement le programme demandé.

## La solution

Passer par le shell de l'image, qui a sa propre commande `kill` :

```bash
docker compose exec memo sh -c 'kill 1'
```

Pour une image sans aucun shell (*distroless*, `scratch`), on envoie le signal depuis l'extérieur, par Docker lui-même :

```bash
docker kill --signal SIGTERM "$(docker compose ps -q memo)"
```

Attention : `docker kill` compte comme un arrêt **voulu**. Avec `restart: unless-stopped`, Docker ne relance pas le conteneur. Pour simuler un vrai plantage, c'est le processus qui doit s'arrêter de lui-même (`kill 1` depuis l'intérieur).

## Pour éviter que ça revienne

- Ne pas installer d'outils de débogage dans les images de production pour se simplifier la vie : chaque outil en plus est une surface d'attaque en plus.
- Pour inspecter un conteneur minimal, lance plutôt un conteneur d'outils dans son espace de noms : `docker run --rm -it --network container:<conteneur> --pid container:<conteneur> nicolaka/netshoot`.
