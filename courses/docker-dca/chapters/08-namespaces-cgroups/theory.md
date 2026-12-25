Rappel du chapitre 00 : **un conteneur est un processus Linux isolé**. Deux mécanismes du noyau font tout le travail.

## Namespaces : ce que le conteneur VOIT

| Namespace | Isole | Dans le conteneur |
|---|---|---|
| `pid` | les processus | l'application est le **PID 1**, elle ne voit pas les processus de l'hôte |
| `net` | le réseau | sa propre interface `eth0`, son IP, ses ports |
| `mnt` | les points de montage | son propre système de fichiers (l'image) |
| `uts` | le nom de machine | son propre hostname |
| `ipc` | la mémoire partagée | pas d'accès à celle des autres |
| `user` | les utilisateurs (UID) | root dans le conteneur peut être non-root sur l'hôte (*userns-remap*) |
| `cgroup` | la vue des cgroups | |

Moyen mnémotechnique : **« PUNIMU »** : **P**id, **U**ts, **N**et, **I**pc, **M**nt, **U**ser.

## cgroups : ce que le conteneur CONSOMME

Les *control groups* limitent **CPU, RAM, I/O disque, nombre de processus**.

> ⚠️ **Sans limite, un conteneur peut consommer toute la machine.** Une fuite mémoire dans Next.js, et c'est l'hôte entier qui rame, ou Postgres qui se fait tuer par l'OOM killer.

| Option `docker run` | Effet |
|---|---|
| `--memory 512m` | RAM max ; au-delà, le processus est tué (**OOMKilled**) |
| `--memory-reservation 256m` | limite « souple » |
| `--cpus 1.5` | au plus 1,5 cœur |
| `--cpu-shares 512` | poids relatif, en cas de contention |
| `--pids-limit 100` | nombre maximal de processus |

Côté hôte, on les retrouve sous `/sys/fs/cgroup/system.slice/docker-<id>.scope/`.

## Pas de magie

Le processus d'un conteneur **apparaît dans `ps` sur l'hôte** comme n'importe quel autre. Et il n'y a **pas de namespace pour le noyau** : tous les conteneurs partagent celui de l'hôte. C'est toute la différence avec une VM.
