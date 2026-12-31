---
title: Trois instances de Mémo
points: 40
checks:
  - name: "/api/sante répond, en passant par nginx"
    run: |-
      curl -s http://127.0.0.1:8090/api/sante
    expect:
      contains: '"statut": "ok"'
  - name: "Les requêtes se répartissent sur les trois instances"
    run: |-
      for i in $(seq 12); do curl -s -D - -o /dev/null http://127.0.0.1:8090/api/sante | tr -d '\r' | grep -i '^x-upstream:' | awk '{print $2}'; done | sort -u | wc -l
    expect:
      equals: "3"
  - name: "Les trois instances partagent les mêmes notes (un seul volume)"
    run: |-
      t="partagee-$(date +%s%N)"; curl -s -o /dev/null -X POST -d "{\"texte\": \"$t\"}" http://127.0.0.1:8090/api/notes; n=0; for s in memo1 memo2 memo3; do docker compose exec -T $s python3 -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:8080/notes').read().decode())" | grep -q "$t" && n=$((n + 1)); done; echo "$n sur 3"
    expect:
      equals: "3 sur 3"
  - name: "nginx transmet l'adresse du client (X-Forwarded-For) et le nom demandé (Host)"
    run: |-
      grep -oE 'proxy_set_header +(X-Forwarded-For|Host) ' nginx/memo.conf | tr -s ' ' | sort -u | wc -l
    expect:
      equals: "2"
hints:
  - "proxy_pass http://memo/; avec le / final : /api/sante arrive sur Mémo comme /sante."
  - "Les instances se joignent par leur nom de service : memo1:8080, memo2:8080, memo3:8080."
---

Ajoute trois instances de Mémo à `compose.yaml`, qui partagent le même volume, et répartis la charge entre elles depuis nginx (l'`upstream` de la théorie, sous `/api/`) :

```bash
cd ~/memo-nginx
git clone --depth 1 --filter=blob:none --sparse https://github.com/Coulibaly0586/pipeline.git /tmp/pipeline
git -C /tmp/pipeline sparse-checkout set projets/obs-memo
cp -r /tmp/pipeline/projets/obs-memo app && rm -rf /tmp/pipeline
```

```yaml
# compose.yaml : trois instances, une seule définition (ancre YAML)
x-memo: &memo
  build: ./app
  image: memo-nginx:2.0.0
  environment:
    MEMO_VERSION: 2.0.0
  volumes:
    - memo_data:/app/data
  restart: unless-stopped

services:
  memo1: *memo
  memo2: *memo
  memo3: *memo
  proxy:
    # … (le service du chapitre 1)
    depends_on: [memo1, memo2, memo3]

volumes:
  memo_data:
```

```bash
docker compose up -d --build
docker compose exec proxy nginx -t && docker compose exec proxy nginx -s reload
for i in 1 2 3 4 5 6; do curl -sI http://127.0.0.1:8090/api/sante | grep -i x-upstream; done
```
