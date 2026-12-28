---
title: "Docker Desktop : récupérer la place qu'il ne rend jamais"
date: 2026-12-28
type: conseil
resume: "Le disque C: est plein, docker system prune libère 25 Go… et Windows n'en voit pas un octet. Le disque virtuel de Docker grossit, mais ne rétrécit jamais seul."
cours: docker-dca
chapitre: 30-nettoyage-images-volumes
tags: [docker, windows, wsl, disque]
auteur: Seydou Coulibaly
---

Sur Windows (et sur macOS), Docker Desktop range images, conteneurs, volumes et cache dans **un seul fichier** : un disque virtuel, `docker_data.vhdx` sous Windows. Ce fichier grossit quand Docker a besoin de place, mais **ne rétrécit jamais** tout seul.

Résultat, un jour de disque plein : `docker system prune` annonce des gigaoctets libérés, et l'Explorateur de fichiers n'en voit aucun. La place est libre **dans** le disque virtuel, pas sur le vrai disque.

## Voir où part la place

```bash
docker system df            # images, conteneurs, volumes, cache de construction
```

Le **cache de construction** (*Build Cache*) est souvent le plus gros, et le plus sûr à vider : il se reconstruit à la prochaine construction.

## Faire le ménage dans Docker, sans risque

```bash
docker builder prune -af    # le cache de construction
docker image prune -af      # les images qu'aucun conteneur n'utilise (elles se retéléchargent)
```

Les **volumes** contiennent des données (des bases, par exemple) : on ne les supprime qu'en sachant ce qu'ils contiennent (`docker volume ls`, puis `docker volume rm` un par un).

## Rendre la place à Windows

Le disque virtuel se compacte, Docker arrêté, depuis un terminal **administrateur** :

```powershell
wsl --shutdown
diskpart
```

puis, dans `diskpart` :

```
select vdisk file="C:\Users\<toi>\AppData\Local\Docker\wsl\disk\docker_data.vhdx"
attach vdisk readonly
compact vdisk
detach vdisk
exit
```

Sur une machine de ce cours, le fichier est passé de **37,9 Go à 9,5 Go**.

## Pour ne plus y penser

- Vider le cache de construction de temps en temps : c'est lui qui grossit le plus vite quand on construit souvent.
- Dans Docker Desktop, **Settings → Resources** : la limite de taille du disque virtuel, pour qu'il ne remplisse pas tout le disque.
- Refaire le compactage après un gros ménage : c'est la seule étape qui rend vraiment la place.
