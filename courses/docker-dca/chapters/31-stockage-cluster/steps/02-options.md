---
title: Créer un volume avec des options du driver local
points: 50
checks:
  - name: "Le volume test_tmpfs utilise le type tmpfs"
    run: |-
      docker volume inspect -f '{{index .Options "type"}}' test_tmpfs
    expect:
      equals: "tmpfs"
  - name: "Sa taille est limitée à 50 Mo"
    run: |-
      docker volume inspect -f '{{index .Options "o"}}' test_tmpfs
    expect:
      contains: "size=50m"
hints:
  - "Les options --opt type, device et o sont celles de la commande mount de Linux."
---

```bash
docker volume create --driver local \
  --opt type=tmpfs --opt device=tmpfs --opt o=size=50m test_tmpfs
docker volume inspect test_tmpfs    # Driver, Options
```

Avec `type=nfs`, la même syntaxe monte un partage réseau (exemple dans la théorie) : c'est la première marche vers un stockage partagé entre plusieurs nœuds.

### À toi de réfléchir

Si demain Nourri tourne sur 3 serveurs, lequel des deux volumes pose le plus de problème, et quelle solution choisirais-tu pour chacun ? (Indice : chapitre 27.)

<details><summary>Une réponse possible</summary>

- `postgres_data` : une base ne se partage pas entre plusieurs instances. Une seule instance Postgres épinglée sur un nœud, ou un stockage bloc réseau (Ceph RBD, disque cloud) attachable au nœud qui l'exécute, ou une base managée.
- `strapi_uploads` : un stockage objet (S3), partagé par toutes les instances de Strapi.

</details>

Une fois l'étape validée : `docker volume rm test_tmpfs`.

✔️ **Fin du module Stockage.**
