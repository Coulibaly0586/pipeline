---
title: "PostgreSQL accepte n'importe quel mot de passe dans son conteneur"
date: 2026-12-28
type: conseil
resume: "Un test de mot de passe qui passe toujours ne prouve rien. Dans l'image officielle de PostgreSQL, la connexion locale ne vérifie aucun mot de passe : il faut tester par le réseau."
cours: vault
chapitre: 05-dynamiques
tags: [postgresql, docker, sécurité, tests]
auteur: Seydou Coulibaly
---

On vient de changer le mot de passe d'un compte PostgreSQL (une rotation, un compte créé par Vault), et on vérifie que l'ancien est refusé :

```bash
docker compose exec -e PGPASSWORD=ancien postgres psql -U postgres -c 'select 1'
```

La commande **réussit**. Pire : elle réussit avec n'importe quel mot de passe, même faux.

## Pourquoi

L'image officielle de PostgreSQL configure son fichier `pg_hba.conf` ainsi :

```
local   all   all                 trust          # par le socket du conteneur : aucun mot de passe
host    all   all   127.0.0.1/32  trust          # par 127.0.0.1 : aucun mot de passe
host    all   all   all           scram-sha-256  # par le réseau : mot de passe vérifié
```

À l'intérieur du conteneur, `psql` sans `-h` (ou avec `-h 127.0.0.1`) passe par une connexion en **trust** : PostgreSQL ne regarde même pas le mot de passe. C'est pratique pour l'administration locale… et trompeur pour un test.

## Tester pour de vrai

Passer **par le réseau**, comme le fera l'application, avec le nom du service :

```bash
docker compose exec -e PGPASSWORD=ancien postgres psql -h postgres -U postgres -c 'select 1'
# psql: error: … FATAL:  password authentication failed for user "postgres"
```

`-h postgres` résout l'adresse du conteneur sur le réseau de Compose : la connexion arrive par la règle `host … scram-sha-256`, et le mot de passe est vérifié.

## La leçon, au-delà de PostgreSQL

Un test qui ne peut pas échouer ne teste rien. Avant de croire un test de sécurité, **fais-le échouer exprès** une fois (un mauvais mot de passe, un jeton sans droit) : s'il passe quand même, il ne vérifie pas ce que tu crois.
