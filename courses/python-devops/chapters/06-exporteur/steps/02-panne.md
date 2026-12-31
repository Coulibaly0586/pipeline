---
title: Dire la panne, sans tomber
points: 35
checks:
  - name: "Mémo injoignable : l'exporteur répond toujours, avec memo_up 0"
    run: |-
      MEMO_URL=http://127.0.0.1:9 PORT=9199 .venv/bin/python exporteur.py > /dev/null 2>&1 & pid=$!; sleep 3; curl -s http://127.0.0.1:9199/metrics | grep -E '^memo_up '; kill "$pid" 2> /dev/null
    expect:
      equals: "memo_up 0.0"
  - name: "Le temps de réponse de Mémo est exposé (memo_sante_duree_secondes)"
    run: |-
      curl -s http://127.0.0.1:9198/metrics | awk '/^memo_sante_duree_secondes /{print ($2 > 0 && $2 < 5) ? "plausible" : "suspect : " $2}'
    expect:
      equals: "plausible"
hints:
  - "Le try/except est dans collect() : en cas de RequestException, memo_up vaut 0, et on n'expose ni memo_notes ni la durée."
  - "La durée : time.perf_counter() avant et après l'appel à /sante."
  - "Après une modification, redémarre l'exporteur : pkill -f exporteur.py, puis la ligne nohup."
---

Un exporteur qui plante quand l'application tombe ne sert à rien : c'est **justement** à ce moment qu'on a besoin de lui. Complète `exporteur.py` :

- Mémo injoignable : l'exporteur répond toujours, avec `memo_up 0` ;
- une troisième jauge, `memo_sante_duree_secondes` : le temps de réponse de `GET /sante`, en secondes.

```bash
cd ~/memo-py
pkill -f exporteur.py; nohup .venv/bin/python exporteur.py > exporteur.log 2>&1 &
sleep 1 && curl -s http://127.0.0.1:9198/metrics | grep memo_
MEMO_URL=http://127.0.0.1:9 PORT=9199 .venv/bin/python exporteur.py &
sleep 2 && curl -s http://127.0.0.1:9199/metrics | grep memo_up; kill %%
```

Dans Prometheus, une alerte sur `memo_up == 0` pendant une minute préviendrait l'astreinte (c'est l'objet du cours Observabilité).
