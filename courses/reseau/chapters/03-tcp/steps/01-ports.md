---
title: Qui écoute, et qui répond
points: 40
checks:
  - name: "ecoute.txt montre Mémo à l'écoute sur 0.0.0.0:8080"
    run: |-
      grep -cE "LISTEN.*0\.0\.0\.0:8080" ecoute.txt
    expect:
      gt: 0
  - name: "ports.txt garde un port ouvert (succeeded) et un port fermé (refused)"
    run: |-
      echo "$(grep -c succeeded ports.txt) $(grep -ci refused ports.txt)" | awk '{print ($1 > 0 && $2 > 0) ? "les deux" : "incomplet"}'
    expect:
      equals: "les deux"
  - name: "Le port 81 du proxy est fermé : refus immédiat"
    run: |-
      docker compose exec -T outils nc -zv -w 3 10.10.1.10 81 2>&1 || true
    expect:
      contains: "refused"
hints:
  - "L'image de Mémo n'a pas ss : lance netshoot dans son espace réseau (--network container:…)."
  - "nc écrit son verdict sur la sortie d'erreur : 2>&1 pour le garder."
---

Mémo n'a aucun outil réseau dans son image. On lance netshoot **dans son espace réseau**, le temps d'une commande :

```bash
cd ~/memo-reseau
docker run --rm --network container:"$(docker compose ps -q memo)" nicolaka/netshoot:v0.17 ss -tlnp | tee ecoute.txt
```

Mémo écoute sur `0.0.0.0:8080` : toutes les interfaces. (La seconde ligne, sur `127.0.0.11`, est le DNS intégré de Docker.)

Depuis `outils`, un port ouvert et un port fermé du proxy, gardés dans `ports.txt` :

```bash
{
  docker compose exec -T outils nc -zv -w 3 10.10.1.10 80
  docker compose exec -T outils nc -zv -w 3 10.10.1.10 81
} 2>&1 | tee ports.txt
```

Le port 80 répond `succeeded` ; le port 81 répond `Connection refused` **aussitôt** : la machine est là, personne n'écoute. Compare avec une adresse où il n'y a personne :

```bash
time docker compose exec -T outils nc -zv -w 3 10.10.1.99 80     # rien : délai dépassé
```

Les connexions en cours, côté proxy (busybox a sa propre version de `netstat`) :

```bash
docker compose exec proxy netstat -tn
```
