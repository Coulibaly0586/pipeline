---
title: Le groupe vert, prêt mais sans trafic
points: 40
checks:
  - name: "Les trois instances vertes tournent en 2.1.0"
    run: |-
      for s in memo-vert1 memo-vert2 memo-vert3; do docker compose exec -T proxy wget -qO- "http://$s:8080/sante" | python3 -c "import json, sys; print(json.load(sys.stdin)['version'])"; done | sort | uniq -c | awk '{print $1, $2}'
    expect:
      equals: "3 2.1.0"
  - name: "Deux groupes dans nginx (memo_bleu, memo_vert), et le groupe actif dans actif.inc"
    run: |-
      echo "$(grep -cE '^ *upstream +memo_(bleu|vert) *\{' nginx/memo.conf) $(grep -cE 'include .*actif\.inc' nginx/memo.conf) $(grep -cE 'map +\$host +\$actif' nginx/actif.inc)"
    expect:
      equals: "2 1 1"
  - name: "La configuration est valide"
    run: |-
      docker compose exec -T proxy nginx -t 2>&1 | tail -n 1
    expect:
      contains: "test is successful"
hints:
  - "Le groupe vert : la même ancre YAML que le bleu, avec MEMO_VERSION: 2.1.0 et une image memo-nginx:2.1.0."
  - "actif.inc au niveau http (dans memo.conf, hors du bloc server) : map $host $actif { default memo_bleu; }"
  - "Monte nginx/actif.inc dans le conteneur, comme securite.inc."
---

Prépare le bleu/vert :

1. trois instances vertes dans `compose.yaml` (`memo-vert1` à `memo-vert3`), en **2.1.0**, sur le même volume de notes ;
2. dans `nginx/memo.conf`, deux groupes, `memo_bleu` (les instances actuelles) et `memo_vert` ;
3. `nginx/actif.inc`, qui désigne le groupe actif (**bleu** pour l'instant), et toutes les `location` de l'API qui passent par `$actif`.

```bash
cd ~/memo-nginx
echo 'map $host $actif { default memo_bleu; }' > nginx/actif.inc
docker compose up -d --build
docker compose exec proxy nginx -t && docker compose exec proxy nginx -s reload
curl -s http://127.0.0.1:8090/api/sante      # toujours 2.0.0 : le vert ne reçoit rien
```
