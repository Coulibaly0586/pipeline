---
title: L'enquête, de bout en bout
points: 25
checks:
  - name: "rapports/enquete.txt note le trace_id d'une requête en erreur"
    run: |-
      grep -oE '\b[0-9a-f]{32}\b' rapports/enquete.txt | head -n 1 | grep -c .
    expect:
      equals: "1"
  - name: "Ce trace_id est bien celui d'une ligne de log en erreur (code 500)"
    run: |-
      id=$(grep -oE '\b[0-9a-f]{32}\b' rapports/enquete.txt | head -n 1); curl -sG http://127.0.0.1:3100/loki/api/v1/query --data-urlencode "query=sum(count_over_time({service=\"memo\"} | json | trace_id=\"$id\" | code >= 500 [7d]))" | python3 -c "import json, sys; r=json.load(sys.stdin)['data']['result']; print(int(float(r[0]['value'][1])) if r else 0)"
    expect:
      gt: 0
  - name: "… et sa trace, dans Tempo, est marquée en erreur"
    run: |-
      id=$(grep -oE '\b[0-9a-f]{32}\b' rapports/enquete.txt | head -n 1); curl -s "http://127.0.0.1:3200/api/v2/traces/$id" | grep -c "STATUS_CODE_ERROR"
    expect:
      gt: 0
  - name: "Le rapport dit quelle étape a échoué"
    run: |-
      grep -ci "chaos" rapports/enquete.txt
    expect:
      gt: 0
hints:
  - "Le trace_id fait 32 caractères hexadécimaux : copie-le tel quel depuis le log."
  - "Dans la trace, le span en erreur et ses enfants disent ce qui s'est passé juste avant."
---

Une panne, comme en vrai :

```bash
mkdir -p rapports
curl -s -X POST -d '{"taux_erreur": 0.5}' http://127.0.0.1:8080/chaos
./charge.sh 40
curl -s -X POST -d '{}' http://127.0.0.1:8080/chaos
```

Mène l'enquête **dans Grafana**, sans ligne de commande :

1. **Métriques** : sur le tableau de bord de Mémo, repère le pic d'erreurs.
2. **Logs** : dans Explore, `{service="memo"} | json | code >= 500` sur la même période.
3. **Trace** : clique sur le bouton **Tempo** d'une ligne en erreur ; regarde quels spans contient la requête et lequel est en erreur.

Écris ce que tu as trouvé dans `rapports/enquete.txt`, par exemple :

```
Enquête du 27/12, 14 h 02
Symptôme : 50 % d'erreurs 500 sur POST et GET /notes pendant 4 minutes (tableau de bord memo).
Trace d'une requête en erreur : 4bf92f3577b34da6a3ce929d0e0e4736
Cause : le span « chaos » précède la réponse 500 ; aucune lecture ni écriture des notes n'a eu lieu.
```

Le trace_id doit être **celui d'une vraie requête en erreur** de ta stack : les vérifications le retrouvent dans Loki et dans Tempo.

✔️ **Fin des chapitres.** Métriques pour détecter, logs pour comprendre, traces pour localiser, et un seul identifiant pour passer de l'un à l'autre. Reste le **projet final** : les sondes de l'extérieur.
