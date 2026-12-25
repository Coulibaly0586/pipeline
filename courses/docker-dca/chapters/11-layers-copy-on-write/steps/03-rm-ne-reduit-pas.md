---
title: Prouver qu'un rm dans un layer suivant ne réduit pas l'image
points: 40
checks:
  - name: "L'image lab-layers:rm pèse toujours plus de 50 Mo"
    run: |-
      docker image inspect lab-layers:rm --format '{{.Size}}'
    expect:
      gt: 50000000
  - name: "L'image lab-layers:same pèse moins de 20 Mo"
    run: |-
      docker image inspect lab-layers:same --format '{{.Size}}'
    expect:
      lt: 20000000
hints:
  - "Les deux Dockerfiles créent le même fichier de 50 Mo. La seule différence : le `rm` est dans le même `RUN`, ou dans un `RUN` séparé."
  - "On utilise /dev/urandom (données aléatoires) pour que le fichier ne puisse pas être compressé."
---

Une petite expérience pour **voir** la règle de la théorie. Crée un dossier de labo :

```bash
mkdir -p ~/nourri/labs/layers && cd ~/nourri/labs/layers
```

**`Dockerfile.rm`** : le fichier est créé, puis supprimé dans un layer **suivant** :

```dockerfile
FROM alpine:3.22
RUN dd if=/dev/urandom of=/gros bs=1M count=50
RUN rm /gros
```

**`Dockerfile.same`** : création et suppression dans le **même** `RUN` :

```dockerfile
FROM alpine:3.22
RUN dd if=/dev/urandom of=/gros bs=1M count=50 && rm /gros
```

Construis les deux et compare :

```bash
docker build -f Dockerfile.rm -t lab-layers:rm .
docker build -f Dockerfile.same -t lab-layers:same .
docker images lab-layers
docker history lab-layers:rm     # le layer de 50 Mo est toujours là
```

`lab-layers:rm` pèse **plus de 50 Mo** alors que `/gros` n'existe plus dans le conteneur. `lab-layers:same` ne pèse que **quelques Mo**, juste Alpine. (Les chiffres exacts varient selon le stockage de Docker, mais l'écart est toujours là.)

✔️ **Ce qu'il faut retenir pour Nourri** : notre image contient l'OS complet, les outils de build, les sources et les devDependencies. **Rien de tout ça n'est utile pour exécuter le site**, et supprimer après coup ne sert à rien. La solution arrive au chapitre 13.
