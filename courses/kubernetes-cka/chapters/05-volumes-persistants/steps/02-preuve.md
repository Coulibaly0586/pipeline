---
title: Prouver la persistance
points: 35
checks:
  - name: "La note a survécu à la suppression du pod"
    run: |-
      curl -s -H 'Host: memo.localhost' http://127.0.0.1:8088/notes
    expect:
      contains: "Persistante sur Kubernetes"
  - name: "Le pod actuel est plus récent que la note (il a bien été recréé)"
    run: |-
      note=$(curl -s -H 'Host: memo.localhost' http://127.0.0.1:8088/notes | python3 -c "import json,sys; print([n['date'] for n in json.load(sys.stdin) if n['texte'] == 'Persistante sur Kubernetes'][0])")
      pod=$(kubectl -n memo get pods -l app=memo -o jsonpath='{.items[0].metadata.creationTimestamp}')
      [ "$(date -d "$pod" +%s)" -gt "$(date -d "$note" +%s)" ]
hints:
  - "La deuxième vérification compare la date de la note à celle du pod : il faut vraiment supprimer le pod après avoir écrit la note."
---

```bash
curl -s -X POST -H 'Host: memo.localhost' -H 'Content-Type: application/json' \
  -d '{"texte": "Persistante sur Kubernetes"}' http://127.0.0.1:8088/notes; echo
kubectl -n memo delete pod -l app=memo
kubectl -n memo rollout status deployment/memo
curl -s -H 'Host: memo.localhost' http://127.0.0.1:8088/notes; echo                       # la note est toujours là
```
