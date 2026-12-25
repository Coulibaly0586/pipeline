---
title: Mettre Next.js à l'échelle derrière Traefik
points: 40
checks:
  - name: "3 instances de nextjs tournent"
    run: |-
      docker compose ps -q --status running nextjs | wc -l
    expect:
      equals: "3"
  - name: "Traefik répartit la charge entre les 3 instances"
    run: |-
      curl -s http://localhost:8080/api/http/services/nextjs@docker | python3 -c "import json,sys; print(len(json.load(sys.stdin)['loadBalancer']['servers']))"
    expect:
      equals: "3"
  - name: "Le site répond toujours"
    run: |-
      for i in $(seq 1 15); do
        code=$(curl -sk -o /dev/null -w '%{http_code}' --resolve nourri.localhost:443:127.0.0.1 https://nourri.localhost)
        [ "$code" = 200 ] && break
        sleep 1
      done
      echo "$code"
    expect:
      equals: "200"
hints:
  - "Le tableau de bord de Traefik (:8080) liste les serveurs du service nextjs@docker."
  - "Laisse les 3 instances tourner le temps de la vérification."
  - "Une erreur 502 juste après le scale ? Les nouvelles instances démarrent encore, mais Traefik leur envoie déjà du trafic. Attends quelques secondes."
---

```bash
docker compose up -d --scale nextjs=3
docker compose ps nextjs                          # nourri-nextjs-1, -2, -3
for i in 1 2 3 4 5 6; do curl -sk https://nourri.localhost -o /dev/null; done
docker compose logs nextjs | tail                 # les requêtes passent par plusieurs instances
curl -s http://localhost:8080/api/http/services/nextjs@docker | python3 -m json.tool
```

Si tu lances les `curl` tout de suite, l'un d'eux peut renvoyer **502 Bad Gateway** : les nouvelles instances sont déjà inscrites chez Traefik mais Next.js n'écoute pas encore. En production, on ajoute un **healthcheck** au service `nextjs` : Traefik ignore les conteneurs qui ne sont pas encore *healthy*, et le passage à l'échelle se fait sans aucune erreur.

Essaie la même chose avec `traefik` : `docker compose up -d --scale traefik=2` échoue, car le port 80 de l'hôte est déjà pris par la première instance.

Une fois l'étape validée, reviens à une instance, puis mets à jour un seul service après une modification du code :

```bash
docker compose up -d --scale nextjs=1
docker compose up -d --build nextjs
```

### 🎉 Bilan : compare avec le corrigé

```bash
diff -r ~/nourri ~/nourri-corrige --exclude=node_modules --exclude=.env --exclude=certs
```

Ta stack doit correspondre à `nourri-corrige/` : Dockerfiles multi-stage, entrypoint, Traefik, Compose avec healthcheck, `.env`, réseaux `web` et `internal`, volumes `postgres_data` et `strapi_uploads`.

Pour aller plus loin : `docker compose build && docker compose push` vers ton registre, puis `cosign sign` sur chaque image (chapitre 20).

✔️ **Fin du cours Docker.** Tu sais installer et configurer Docker, comprendre un conteneur de l'intérieur, construire des images optimisées, gérer un registre, maîtriser le réseau, persister les données et orchestrer une stack complète.
