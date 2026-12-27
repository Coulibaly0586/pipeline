---
title: 502 et 504
points: 40
checks:
  - name: "codes.txt garde un 502 (Mémo arrêté) et un 504 (Mémo trop lent)"
    run: |-
      echo "$(grep -c 502 codes.txt) $(grep -c 504 codes.txt)" | awk '{print ($1 > 0 && $2 > 0) ? "les deux" : "incomplet"}'
    expect:
      equals: "les deux"
  - name: "Mémo est revenu à la normale (mode chaos désactivé)"
    run: |-
      docker compose exec -T outils curl -skL http://www.memo.lab/chaos
    expect:
      contains: '"latence_ms": 0'
  - name: "Le proxy coupe une application muette au bout de 2 secondes"
    run: |-
      docker compose exec -T proxy nginx -T 2>/dev/null | grep -cE "proxy_read_timeout +2s;"
    expect:
      gt: 0
hints:
  - "Le mode chaos de Mémo : POST /chaos avec {\"latence_ms\": 3000}, puis {} pour revenir à la normale."
  - "-w '%{http_code}' fait afficher le code de retour par curl."
---

Deux pannes, et ce que le client en voit. D'abord, Mémo arrêté :

```bash
cd ~/memo-reseau
docker compose stop memo
sleep 6                                   # le proxy relit le DNS : memo n'existe plus
docker compose exec -T outils curl -s -o /dev/null -w 'Mémo arrêté : %{http_code}\n' http://www.memo.lab/sante | tee codes.txt
docker compose start memo
sleep 3
```

Ensuite, Mémo **lent** : son mode chaos ajoute 3 secondes à chaque requête sur `/notes`, au-delà du `proxy_read_timeout` de 2 secondes.

```bash
docker compose exec -T outils curl -s -X POST -d '{"latence_ms": 3000}' http://www.memo.lab/chaos
docker compose exec -T outils curl -s -o /dev/null -w 'Mémo trop lent : %{http_code}\n' http://www.memo.lab/notes | tee -a codes.txt
docker compose exec -T outils curl -s -X POST -d '{}' http://www.memo.lab/chaos
docker compose logs --tail 5 proxy        # « upstream timed out » : nginx a coupé
```

Le `502` dit « personne ne répond » : chercher du côté de l'application (est-elle lancée ? écoute-t-elle sur le bon port ?). Le `504` dit « elle répond trop lentement » : chercher ce qui la ralentit, ou ajuster le délai **en connaissance de cause** (un délai trop long garde les connexions ouvertes et épuise le proxy).
