---
title: "Panne 1 : Next.js coupé de Strapi"
points: 30
checks:
  - name: "nextjs est de nouveau sur ses deux réseaux"
    run: |-
      docker inspect -f '{{len .NetworkSettings.Networks}}' nextjs
    expect:
      equals: "2"
  - name: "La page affiche de nouveau les recettes"
    run: |-
      docker exec nextjs wget -qO- http://127.0.0.1:3000
    expect:
      exit_code: 0
      not_contains: "Strapi injoignable"
hints:
  - "On interroge la page depuis l'intérieur du conteneur : déconnecté de tout réseau, il ne serait plus joignable de l'extérieur."
  - "127.0.0.1 et pas localhost : dans l'image Alpine, localhost désigne d'abord ::1 (IPv6), alors que Next.js n'écoute qu'en IPv4."
---

Provoque la panne :

```bash
docker network disconnect nourri_internal nextjs
docker network disconnect nourri_web nextjs
# Next.js tourne toujours : on interroge sa page depuis l'intérieur
docker exec nextjs wget -qO- http://127.0.0.1:3000 | grep -o "Strapi injoignable[^<]*"
docker exec nextjs nslookup strapi             # échoue : plus aucun réseau commun
docker inspect nextjs --format '{{json .NetworkSettings.Networks}}'   # {} vide
```

> ⚠️ Pourquoi `127.0.0.1` et pas `localhost` ? Dans l'image Alpine, `localhost` se résout d'abord en **`::1` (IPv6)**, alors que Next.js écoute sur `0.0.0.0`, c'est-à-dire en **IPv4 seulement**. `wget` (BusyBox) n'essaie pas l'IPv4 ensuite : il répond « Connection refused » alors que tout fonctionne. Un vrai cas de diagnostic : `getent hosts localhost` le révèle.

Diagnostic : le conteneur tourne (étape 1 de la méthode), mais il n'est plus sur aucun réseau (étape 2). Répare :

```bash
docker network connect nourri_internal nextjs && docker network connect nourri_web nextjs
docker exec nextjs wget -qO- http://127.0.0.1:3000 | grep -c "card"   # les recettes sont revenues
```
