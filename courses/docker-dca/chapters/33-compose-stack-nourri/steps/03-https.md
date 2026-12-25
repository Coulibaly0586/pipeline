---
title: Tester les routes HTTPS
points: 30
checks:
  - name: "Le site affiche les recettes en HTTPS (nourri.localhost)"
    run: |-
      curl -sk --resolve nourri.localhost:443:127.0.0.1 https://nourri.localhost | grep -c '<h2>'
    expect:
      gt: 0
  - name: "L'API Strapi répond en HTTPS (strapi.nourri.localhost)"
    run: |-
      curl -sk --resolve strapi.nourri.localhost:443:127.0.0.1 https://strapi.nourri.localhost/api/recettes
    expect:
      exit_code: 0
      contains: '"data"'
  - name: "HTTP redirige vers HTTPS"
    run: |-
      curl -s -o /dev/null -w '%{http_code}' --resolve nourri.localhost:80:127.0.0.1 http://nourri.localhost
    expect:
      matches: "^30[178]$"
hints:
  - "La page n'affiche aucune recette ? Vérifie STRAPI_URL dans le service nextjs : http://strapi:1337, le nom du service."
---

```bash
curl -k https://nourri.localhost | grep -o "<h2>[^<]*</h2>"      # les recettes
curl -k https://strapi.nourri.localhost/api/recettes | head -c 200
curl -I http://nourri.localhost                                  # 301/308 vers https
```

Dans le navigateur : `https://nourri.localhost` (accepte le certificat), `https://strapi.nourri.localhost/admin`, et le tableau de bord `http://IP_VM:8080`.

⚠️ **Laisse la stack tourner** pour le chapitre suivant.
