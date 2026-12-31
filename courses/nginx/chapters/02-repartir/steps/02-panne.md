---
title: Une instance tombe, personne ne le voit
points: 40
imprevu: true
checks:
  - name: "Une instance arrêtée : 30 requêtes, zéro erreur"
    run: |-
      docker compose stop memo2 > /dev/null 2>&1; e=0; for i in $(seq 30); do c=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8090/api/sante); [ "$c" = 200 ] || e=$((e + 1)); done; docker compose start memo2 > /dev/null 2>&1; echo "$e erreurs"
    expect:
      equals: "0 erreurs"
  - name: "Les instances en panne sont écartées (max_fails, fail_timeout)"
    run: |-
      grep -cE 'server +memo[123]:8080 +max_fails=[0-9]+ +fail_timeout=[0-9]+s' nginx/memo.conf
    expect:
      equals: "3"
  - name: "Une requête échouée est rejouée sur une autre instance (proxy_next_upstream)"
    run: |-
      grep -cE 'proxy_next_upstream .*error.*timeout' nginx/memo.conf
    expect:
      gt: 0
  - name: "L'instance revenue reprend sa part du travail"
    run: |-
      sleep 12; for i in $(seq 12); do curl -s -D - -o /dev/null http://127.0.0.1:8090/api/sante | tr -d '\r' | grep -i '^x-upstream:' | awk '{print $2}'; done | sort -u | wc -l
    expect:
      equals: "3"
hints:
  - "Sans proxy_next_upstream, la requête qui tombe sur l'instance arrêtée renvoie une 502 au client."
  - "L'instance revenue est réessayée au bout de fail_timeout : attends quelques secondes."
---

> **14 h 05, le support :** « Le serveur qui héberge une des instances de Mémo vient de redémarrer pour une mise à jour de sécurité. Est-ce que les clients ont vu des erreurs ? »

Fais en sorte que la réponse soit **non** : une instance arrêtée ne doit provoquer **aucune** erreur pour les clients.

- les instances en panne sont écartées (`max_fails`, `fail_timeout`) ;
- une requête qui échoue est rejouée sur une autre instance (`proxy_next_upstream`).

```bash
cd ~/memo-nginx
docker compose stop memo2
for i in $(seq 20); do curl -s -o /dev/null -w '%{http_code} ' http://127.0.0.1:8090/api/sante; done; echo
docker compose start memo2
```
