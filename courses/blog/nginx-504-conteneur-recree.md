---
title: "nginx renvoie 504 alors que l'application est arrêtée"
date: 2026-12-28
type: erreur
resume: "L'application est arrêtée, on attend un 502 immédiat, et nginx fait patienter le client avant un 504. La faute à une adresse résolue une seule fois, au démarrage."
cours: reseau
chapitre: 04-http
tags: [nginx, docker, dns, proxy]
auteur: Seydou Coulibaly
symptome: "upstream timed out (110: Connection timed out) while connecting to upstream"
---

## Le symptôme

Derrière nginx, on arrête l'application pour vérifier le comportement du proxy (`docker compose stop memo`). On s'attend à un **502** immédiat (« personne ne répond »). À la place, le client attend plusieurs secondes, puis reçoit un **504**, et le journal de nginx dit :

```
upstream timed out (110: Connection timed out) while connecting to upstream
```

## La cause

Avec `proxy_pass http://memo:8080;` écrit en dur, nginx résout le nom `memo` **une seule fois**, au démarrage, et garde l'adresse IP pour toujours.

Quand le conteneur s'arrête, son adresse disparaît du réseau Docker. nginx envoie toujours ses paquets vers cette adresse : personne ne répond, pas même un refus. Il attend donc jusqu'au délai de connexion, d'où le 504.

Le jour où le conteneur est **recréé** avec une autre adresse, c'est pire : nginx continue d'appeler l'ancienne, et l'application semble en panne alors qu'elle tourne.

## La solution

Faire relire le DNS de Docker par nginx, avec `resolver`, et mettre le nom dans une **variable** : nginx ne résout un `proxy_pass` à variable qu'au moment de la requête.

```nginx
# Le DNS intégré de Docker : les noms des services sont relus toutes les 5 secondes
resolver 127.0.0.11 valid=5s ipv6=off;

server {
    listen 80;
    server_name www.memo.lab;

    location / {
        set $amont http://memo:8080;
        proxy_pass $amont;
    }
}
```

```bash
docker compose exec proxy nginx -t && docker compose exec proxy nginx -s reload
```

L'application arrêtée, le nom ne se résout plus : nginx répond aussitôt **502**, et retrouve l'application dès qu'elle revient, même avec une nouvelle adresse.

## Pour éviter que ça revienne

- Dès qu'un proxy parle à des conteneurs (ou à des pods), considère que leur adresse **change** : `resolver` et variable, ou un outil qui suit les conteneurs lui-même (Traefik).
- Teste les deux pannes avant la production : application arrêtée (502 attendu) et application lente (504 attendu). Deux codes différents, deux pistes de dépannage différentes.
