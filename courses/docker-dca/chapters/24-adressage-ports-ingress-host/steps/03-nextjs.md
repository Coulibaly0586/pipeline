---
title: Next.js publié temporairement, et lecture des adresses
points: 30
checks:
  - name: "nextjs publie son port 3000 sur l'hôte"
    run: |-
      docker port nextjs 3000/tcp
    expect:
      contains: ":3000"
  - name: "nextjs est sur les deux réseaux"
    run: |-
      docker inspect -f '{{len .NetworkSettings.Networks}}' nextjs
    expect:
      equals: "2"
  - name: "Le site affiche les recettes (Strapi est joint)"
    run: |-
      curl -s http://localhost:3000
    expect:
      exit_code: 0
      not_contains: "Strapi injoignable"
hints:
  - "Un réseau --internal ne peut pas publier de port vers l'hôte : crée nextjs sur nourri_web, puis connecte-le à nourri_internal."
  - "Si le site affiche « Strapi injoignable », attends que Strapi ait fini de démarrer (docker logs strapi)."
---

On publie le port 3000 **temporairement**, en attendant Traefik :

```bash
# ⚠️ créé sur nourri_web : un réseau --internal ne peut pas publier de port
docker run -d --name nextjs --network nourri_web -p 3000:3000 nourri-nextjs:1.0.0
docker network connect nourri_internal nextjs
```

Lis les adresses et les ports de la stack :

```bash
for c in postgres strapi nextjs; do
  echo -n "$c : "; docker inspect $c --format '{{range $k,$v := .NetworkSettings.Networks}}{{$k}}={{$v.IPAddress}} {{end}}'; echo
done
docker port nextjs          # 3000/tcp -> 0.0.0.0:3000
```

Ouvre `http://IP_VM:3000` : les recettes s'affichent.

⚠️ **Laisse ces 3 conteneurs tourner** : les chapitres 25 et 26 les utilisent.
