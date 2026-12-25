---
title: Joindre les services par leur nom
points: 30
checks:
  - name: "nextjs utilise le DNS embarqué 127.0.0.11"
    run: |-
      docker exec nextjs cat /etc/resolv.conf
    expect:
      contains: "127.0.0.11"
  - name: "Depuis nextjs, le nom strapi se résout"
    run: |-
      docker exec nextjs nslookup strapi
    expect:
      exit_code: 0
  - name: "Depuis strapi, le nom postgres se résout"
    run: |-
      docker exec strapi nslookup postgres
    expect:
      exit_code: 0
hints:
  - "Les conteneurs postgres, strapi et nextjs du chapitre 24 doivent tourner."
---

```bash
docker exec nextjs cat /etc/resolv.conf                 # nameserver 127.0.0.11
docker exec nextjs nslookup strapi                      # l'IP de strapi
docker exec strapi nslookup postgres
docker exec nextjs wget -qO- http://strapi:1337/api/recettes | head -c 200   # l'appel que fait la page
```

C'est exactement ce que font les applications : Next.js appelle `http://strapi:1337`, Strapi se connecte à `postgres:5432`. Aucune adresse IP nulle part.
