---
title: L'arrêter proprement avec SIGTERM
points: 45
checks:
  - name: "Mémo a reçu SIGTERM et s'est arrêté proprement"
    run: |-
      grep -q "arrêt propre (SIGTERM)" logs/memo-manuel.log
  - name: "Le processus n'existe plus"
    run: |-
      ! kill -0 "$(cat logs/memo.pid)" 2>/dev/null
hints:
  - "kill sans option envoie SIGTERM (15) ; kill -9 ne laisserait pas Mémo écrire « arrêt propre »."
  - "kill -0 n'envoie rien : il teste seulement si le processus existe."
---

```bash
cd ~/serveur
kill -TERM "$(cat logs/memo.pid)"      # identique à : kill "$(cat logs/memo.pid)"
sleep 1
tail -2 logs/memo-manuel.log            # memo: arrêt propre (SIGTERM)
kill -0 "$(cat logs/memo.pid)" && echo "toujours là" || echo "terminé"
ss -ltn | grep 8080 || echo "port 8080 libre"
```

Pour comparer (facultatif), relance-le et tue-le avec `kill -9` : le journal ne contient **aucune** ligne « arrêt propre ». Puis relance-le et arrête-le à nouveau avec SIGTERM, pour que les vérifications passent.

Lancer un service à la main avec `nohup`, c'est fragile : rien ne le relance s'il plante, rien ne le démarre au boot. C'est le travail de **systemd**, au chapitre suivant.
