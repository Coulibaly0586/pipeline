---
title: Des journaux en JSON
points: 40
checks:
  - name: "La dernière requête a sa ligne de journal en JSON, avec les champs attendus"
    run: |-
      curl -s -o /dev/null "http://127.0.0.1:8090/api/sante?sonde=$(date +%s)"; sleep 1; docker compose logs --no-log-prefix proxy 2>&1 | grep '^{' | tail -n 1 | python3 -c "import json, sys; d = json.loads(sys.stdin.read()); print(' '.join(k for k in ('date', 'client', 'requete', 'statut', 'duree', 'amont', 'duree_amont', 'cache') if k in d))"
    expect:
      equals: "date client requete statut duree amont duree_amont cache"
  - name: "Le statut est un nombre, et l'instance qui a répondu est notée"
    run: |-
      curl -s -o /dev/null http://127.0.0.1:8090/api/sante; sleep 1; docker compose logs --no-log-prefix proxy 2>&1 | grep '^{' | grep '/api/sante' | tail -n 1 | python3 -c "import json, sys; d = json.loads(sys.stdin.read()); print(type(d['statut']).__name__, ':8080' in d['amont'])"
    expect:
      equals: "int True"
  - name: "outils/journal.sh résume le journal : une ligne par code de réponse, et le temps moyen"
    run: |-
      ./outils/journal.sh 2> /dev/null | grep -cE '^(200 : [0-9]+|temps moyen : [0-9.]+ s)$'
    expect:
      gt: 1
hints:
  - "escape=json dans log_format : les guillemets d'une requête ne cassent pas le JSON."
  - "Le statut sans guillemets dans le format (\"statut\":$status) : c'est un nombre en JSON."
  - "Pour journal.sh : docker compose logs --no-log-prefix proxy | grep '^{' | python3 -c '…' (json.loads sur chaque ligne)."
---

Passe les journaux d'accès en JSON (le format de la théorie), puis écris `outils/journal.sh`, qui résume le journal du proxy :

```text
200 : 1184
404 : 3
429 : 27
temps moyen : 0.004 s
```

- une ligne par code de réponse, `CODE : NOMBRE` ;
- une ligne `temps moyen : X s` (la moyenne de `duree`).

```bash
cd ~/memo-nginx
docker compose exec proxy nginx -t && docker compose exec proxy nginx -s reload
docker compose logs --no-log-prefix proxy | grep '^{' | tail -n 3
mkdir -p outils && chmod +x outils/journal.sh && ./outils/journal.sh
```
