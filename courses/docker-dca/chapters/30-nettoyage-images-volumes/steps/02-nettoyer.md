---
title: Nettoyer pas à pas
points: 35
checks:
  - name: "Aucun conteneur arrêté ne traîne"
    run: |-
      docker ps -aq -f status=exited | wc -l
    expect:
      equals: "0"
  - name: "Aucune image dangling"
    run: |-
      docker images -qf dangling=true | wc -l
    expect:
      equals: "0"
  - name: "Aucun volume anonyme orphelin"
    run: |-
      docker volume ls -qf dangling=true | grep -cE '^[0-9a-f]{64}$'
    expect:
      equals: "0"
hints:
  - "docker volume prune (sans -a) ne supprime que les volumes anonymes : postgres_data et strapi_uploads ne risquent rien."
---

Une commande à la fois, en regardant ce qu'elle annonce avant de confirmer :

```bash
docker container prune          # 1. conteneurs arrêtés
docker image prune              # 2. images dangling
docker rmi nourri-nextjs:naive nourri-nextjs:cache nourri-nextjs:builder nourri-strapi:naive   # 3. images de test
docker builder prune            # 4. cache de build (le prochain build sera plus long)
docker volume prune             # 5. volumes ANONYMES orphelins
docker system df                # 6. compare avec l'étape 1
```

Certaines images de l'étape 3 n'existent peut-être plus chez toi : `docker rmi` le signale, ce n'est pas grave.
