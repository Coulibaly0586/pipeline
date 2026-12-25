## Les 4 services et leurs responsabilités

| Service | Rôle | Réseaux | Ports publiés |
|---|---|---|---|
| **traefik** | reverse proxy HTTPS, **point d'entrée unique** | web | 80, 443 (+ 8080 tableau de bord) |
| **nextjs** | le site, rendu côté serveur | web + internal | aucun |
| **strapi** | CMS et API | web + internal | aucun |
| **postgres** | la base, **uniquement en interne** | internal | aucun |

## build et image ensemble

```yaml
  nextjs:
    build:
      context: ./nextjs        # le dossier du Dockerfile
      args:                    # les ARG du Dockerfile (chapitre 15)
        NEXT_PUBLIC_SITE_URL: https://nourri.localhost
    image: nourri-nextjs:1.0.0 # le nom donné à l'image construite
```

`docker compose build` construit **et** tague ; `docker compose push` envoie au registre. Si l'image existe déjà, `up` la réutilise sans reconstruire (`--build` pour forcer).

## Des réseaux au nom fixe

```yaml
networks:
  web:
    name: nourri_web           # nom exact, attendu par traefik.yml (network: nourri_web)
  internal:
    name: nourri_internal
    internal: true             # aucun accès vers l'extérieur
```

## Les labels Traefik

- `traefik.enable=true` : à exposer (puisque `exposedByDefault: false`) ;
- `traefik.http.routers.<nom>.rule=Host(...)` : pour quel domaine ;
- `...entrypoints=websecure` et `...tls=true` : en HTTPS, sur le port 443 ;
- `traefik.http.services.<nom>.loadbalancer.server.port=3000` : le port **interne** du conteneur.

## Les domaines .localhost

`*.localhost` désigne toujours la machine locale : curl et les navigateurs le résolvent vers `127.0.0.1` sans DNS. Depuis Windows, vers la VM : ajoute `IP_VM nourri.localhost strapi.nourri.localhost` dans `C:\Windows\System32\drivers\etc\hosts`.
