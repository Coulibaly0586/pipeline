---
title: Faire tourner l'image durcie
points: 40
checks:
  - name: "Le conteneur vigie tourne et se déclare en bonne santé (HEALTHCHECK)"
    run: |-
      docker inspect -f '{{.State.Health.Status}}' "$(docker compose ps -q vigie)"
    expect:
      equals: "healthy"
  - name: "Il ne tourne pas en root"
    run: |-
      docker compose exec -T vigie id -u
    expect:
      equals: "10001"
  - name: "Son système de fichiers est en lecture seule"
    run: |-
      docker compose exec -T vigie sh -c 'touch /app/essai 2>/dev/null && echo modifiable || echo lecture-seule'
    expect:
      equals: "lecture-seule"
  - name: "Les injections sont neutralisées : un nom d'hôte piégé est refusé"
    run: |-
      curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:8000/diagnostic?hote=x;id"
    expect:
      equals: "400"
hints:
  - "L'état passe de « starting » à « healthy » au bout d'un intervalle (30 s) : patiente avant de vérifier."
  - "Le 400 est voulu : la saisie est refusée au lieu d'exécuter « id »."
---

```bash
cd ~/vigie
docker compose up -d
docker compose ps                         # (health: starting) puis (healthy)
curl -s http://127.0.0.1:8000/sante; echo
curl -s "http://127.0.0.1:8000/sites?nom=pipeline"; echo
curl -s "http://127.0.0.1:8000/sites?nom=' OR '1'='1"; echo      # []  : l'injection SQL ne marche plus
curl -s "http://127.0.0.1:8000/diagnostic?hote=x;id"; echo        # 400 : nom d'hôte invalide
docker compose exec vigie id               # uid=10001
```

Laisse le conteneur tourner pour la vérification. Tu l'arrêteras au chapitre 8.
