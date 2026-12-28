---
title: "GitLab : le job réussit, mais ses artefacts ne partent pas"
date: 2026-12-28
type: erreur
resume: "Le clone marche, le script aussi, et pourtant le job échoue à la toute fin, en envoyant ses artefacts. Le runner et ses jobs ne voient pas GitLab à la même adresse."
cours: gitlab-ci
chapitre: 03-artefacts
tags: [gitlab, runner, docker, réseau]
auteur: Seydou Coulibaly
symptome: "Uploading artifacts to coordinator... error  error=couldn't execute POST against http://gitlab:8929/api/v4/jobs/42/artifacts: dial tcp: lookup gitlab: no such host"
---

## Le symptôme

Un runner GitLab auto-hébergé, avec l'exécuteur Docker. Les premiers pipelines passent. Puis on ajoute un rapport de tests (`artifacts: reports: junit`) et le job échoue **après** avoir exécuté son script :

```
Uploading artifacts to coordinator... error  error=couldn't execute POST against
http://gitlab:8929/api/v4/jobs/42/artifacts: dial tcp: lookup gitlab: no such host
```

## La cause

Trois acteurs parlent à GitLab, et ils ne sont pas forcément sur le même réseau :

| Qui | Avec quelle adresse |
|---|---|
| le runner (son conteneur) | l'`url` donnée à `gitlab-runner register` |
| le job, pour cloner | l'`external_url` de GitLab (ou `clone_url`) |
| le conteneur **auxiliaire** du runner, qui envoie artefacts et cache | l'`url` du runner, mais depuis le réseau des jobs |

Ici, le runner avait été enregistré avec `http://gitlab:8929` (le nom du service dans Compose), et les jobs tournaient sur le réseau de l'hôte (`network_mode = "host"`). Sur ce réseau, le nom `gitlab` n'existe pas. Le clone passait (il utilisait `localhost:8929`), mais l'envoi des artefacts, lui, partait vers `gitlab`.

## La solution

Donner à tout le monde **la même** adresse de GitLab. Dans un lab où les jobs utilisent le réseau de l'hôte, le runner y va aussi :

```yaml
  runner:
    image: gitlab/gitlab-runner:v19.6.2
    network_mode: host
```

puis on enregistre le runner avec l'adresse que voient les jobs :

```bash
docker compose exec runner gitlab-runner register --non-interactive \
  --url http://localhost:8929 --token "$jeton_runner" \
  --executor docker --docker-image python:3.13-slim --docker-network-mode host
```

En production, la bonne réponse est plus simple encore : GitLab a un vrai nom DNS (`gitlab.entreprise.fr`), résolu partout de la même façon.

## Pour éviter que ça revienne

- Un nom de service Compose n'existe **que** dans le réseau de Compose. Dès que quelque chose tourne ailleurs (le réseau de l'hôte, un autre réseau), il ne le voit pas.
- Un pipeline de test qui exerce **toute** la chaîne (clone, cache, artefacts) dès le premier jour : l'erreur serait apparue tout de suite, pas au troisième chapitre.
