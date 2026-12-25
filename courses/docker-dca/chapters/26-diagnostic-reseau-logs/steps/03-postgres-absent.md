---
title: "Panne 3 : Strapi ne trouve plus PostgreSQL"
points: 30
checks:
  - name: "Strapi a attendu PostgreSQL au moins deux fois (démarrage initial + la panne)"
    run: |-
      docker logs strapi 2>&1 | grep -c "Attente de PostgreSQL"
    expect:
      gt: 1
  - name: "Strapi a redémarré et tourne de nouveau"
    run: |-
      docker inspect -f '{{.State.Running}}' strapi
    expect:
      equals: "true"
  - name: "PostgreSQL tourne de nouveau"
    run: |-
      docker inspect -f '{{.State.Running}}' postgres
    expect:
      equals: "true"
hints:
  - "Le message « Attente de PostgreSQL » vient de l'entrypoint écrit au chapitre 14 : c'est lui qui rend la panne lisible."
  - "Les logs d'un conteneur sont conservés à travers ses redémarrages : chaque démarrage de Strapi y ajoute une ligne « Attente de PostgreSQL »."
---

```bash
docker stop postgres
docker restart strapi
docker logs -f strapi       # [entrypoint] Attente de PostgreSQL sur postgres:5432…
```

Le garde-fou du chapitre 14 fait son travail : au lieu de planter avec une erreur obscure, Strapi **dit ce qu'il attend**. Remets la base :

```bash
docker start postgres
docker restart strapi       # si Strapi a abandonné entre-temps (60 s)
```

### Fin du module : on nettoie la stack manuelle

Une fois les trois pannes validées :

```bash
docker rm -f nextjs strapi postgres
```

Lancer une stack à la main est **long et source d'erreurs** : c'est exactement ce que Docker Compose va régler. Garde les réseaux pour l'instant.
