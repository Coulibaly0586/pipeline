---
title: Vérifier les ressources de la VM
points: 10
checks:
  - name: "La VM a au moins 2 cœurs"
    run: |-
      nproc
    expect:
      gt: 1
  - name: "La VM a au moins 2 Go de RAM"
    run: |-
      awk '/MemTotal/ {print $2}' /proc/meminfo
    expect:
      gt: 1900000
  - name: "Il reste plus de 10 Go libres sur le disque système"
    run: |-
      df --output=avail -B1 / | tail -n 1
    expect:
      gt: 10000000000
hints:
  - "Si une vérification échoue, augmente les ressources de la VM dans ton hyperviseur (VirtualBox, Multipass, Proxmox…) avant d'aller plus loin."
---

Avant d'installer quoi que ce soit, vérifie que la VM tiendra la stack Nourri : le build de l'administration Strapi est gourmand.

```bash
nproc          # nombre de cœurs
free -h        # mémoire
df -h /        # espace disque libre
```

Si le disque est juste, garde en tête que **chaque image Node naïve pèse environ 1 Go** : on verra au chapitre 13 comment les faire maigrir.
