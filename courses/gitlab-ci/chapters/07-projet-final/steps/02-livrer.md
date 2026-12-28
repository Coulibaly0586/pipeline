---
title: L'image et la recette de stats
points: 35
checks:
  - name: "Le registre de root/stats contient l'image du commit de main"
    run: |-
      T=$(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-); sha=$(curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fstats/repository/branches/main" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; print(json.load(sys.stdin)['commit']['short_id'])"); curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fstats/registry/repositories?tags=true" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; print('$sha' in [t['name'] for r in json.load(sys.stdin) for t in r.get('tags', [])])"
    expect:
      equals: "True"
  - name: "La recette de stats tourne le dernier commit de main"
    run: |-
      sha=$(curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fstats/repository/branches/main" -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" | python3 -c "import json, sys; print(json.load(sys.stdin)['commit']['short_id'])"); echo "$(docker inspect -f '{{.Config.Image}}' stats-recette) $sha" | awk '{print ($1 == "localhost:5050/root/stats:" $2) ? "à jour" : $1 " au lieu de " $2}'
    expect:
      equals: "à jour"
  - name: "GitLab a enregistré ce déploiement dans l'environnement recette-stats"
    run: |-
      T=$(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-); main=$(curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fstats/repository/branches/main" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; print(json.load(sys.stdin)['commit']['id'])"); curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fstats/deployments?environment=recette-stats&status=success&order_by=id&sort=desc&per_page=1" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; d=json.load(sys.stdin); print(bool(d) and d[0]['sha'] == '$main')"
    expect:
      equals: "True"
  - name: "stats répond en recette, sur http://localhost:8093"
    run: |-
      curl -s http://127.0.0.1:8093/sante
    expect:
      contains: '"statut": "ok"'
hints:
  - "Les modèles .docker et .sur-main de root/memo font déjà la connexion au registre et la règle « main »."
  - "Le port publié du conteneur : -p 127.0.0.1:8093:8080."
---

Construis l'image de `stats` sur `main`, et déploie-la dans l'environnement `recette-stats` (voir le tableau des exigences).

Les vérifications comparent le commit de `main`, l'image du registre, l'image du conteneur `stats-recette` et le dernier déploiement enregistré par GitLab : les quatre doivent parler du même commit.
