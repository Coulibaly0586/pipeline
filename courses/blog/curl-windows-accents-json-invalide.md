---
title: "Sous Windows, les accents cassent le JSON envoyé par curl"
date: 2026-12-29
type: erreur
resume: "Le même script envoie des notes accentuées sans souci sous Linux. Sous Git Bash, l'API répond « JSON invalide » dès qu'un accent apparaît : le curl de Windows ne reçoit pas de l'UTF-8."
cours: reseau
chapitre: 04-http
tags: [curl, windows, utf-8, json]
auteur: Seydou Coulibaly
symptome: "{\"erreur\": \"JSON invalide\"}"
---

## Le symptôme

Un script ajoute des notes à une API :

```bash
curl -s -X POST -d '{"texte": "Noël à préparer"}' http://127.0.0.1:8096/notes
```

Sous Linux, ça marche. Sous Windows, dans Git Bash, les notes **sans** accent passent, celles **avec** accent sont refusées :

```
{"erreur": "JSON invalide"}
```

## La cause

Le `curl` de Git Bash est souvent **le curl natif de Windows** (`/mingw64/bin/curl`, ou celui de `C:\Windows\System32`) :

```bash
command -v curl
```

Bash lui passe ses arguments, que Windows convertit selon la **page de code** de la console (souvent Windows-1252), pas en UTF-8. Le « ë » arrive en octets qui ne forment pas de l'UTF-8 valide, et l'API, qui attend de l'UTF-8, rejette le corps. Positionner `LANG=C.UTF-8` ne suffit pas : la conversion a lieu côté Windows.

## La solution

Ne pas faire transiter le texte par la ligne de commande : écrire le corps dans un fichier (UTF-8), et le faire lire par curl.

```bash
printf '%s' '{"texte": "Noël à préparer"}' > corps.json
curl -s -X POST --data-binary @corps.json -H 'Content-Type: application/json' http://127.0.0.1:8096/notes
```

Ou, plus simple pour les scripts : les lancer **sous Linux** (WSL, une VM, un conteneur), l'environnement auquel ils sont destinés.

## Pour éviter que ça revienne

- Teste tes scripts là où ils tourneront : un script d'exploitation Linux se valide sous Linux, pas dans Git Bash.
- Pour un corps JSON, `--data-binary @fichier` envoie les octets tels quels ; `-d` peut aussi retirer les retours à la ligne.
- Un JSON fabriqué à partir de variables passe par `jq -n --arg` : les guillemets et les caractères spéciaux sont échappés correctement.
