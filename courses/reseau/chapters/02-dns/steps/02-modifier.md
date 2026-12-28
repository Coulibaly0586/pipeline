---
title: Modifier la zone, et lire les erreurs
points: 40
checks:
  - name: "api.memo.lab pointe vers le proxy"
    run: |-
      docker compose exec -T outils dig +short api.memo.lab | tail -n 1
    expect:
      equals: "10.10.1.10"
  - name: "Le numéro de série a augmenté"
    run: |-
      docker compose exec -T outils dig @10.10.1.53 +short memo.lab SOA | awk '{print $3}'
    expect:
      gt: 2026122701
  - name: "dns.txt distingue un nom inexistant (NXDOMAIN) d'un serveur muet (timed out)"
    run: |-
      echo "$(grep -c NXDOMAIN dns.txt) $(grep -ci 'timed out' dns.txt)" | awk '{print ($1 > 0 && $2 > 0) ? "les deux" : "incomplet"}'
    expect:
      equals: "les deux"
hints:
  - "Sans nouveau numéro de série, CoreDNS garde l'ancienne zone : il ne relit le fichier que si le SOA a changé."
  - "dig @10.10.1.99 … interroge une adresse où personne ne répond : c'est le cas du serveur muet."
---

Une nouvelle entrée, `api`, et le numéro de série qui **augmente**. Dans `dns/memo.lab.zone`, ajoute la ligne :

```text
api     IN CNAME proxy
```

et passe le numéro de série du SOA de `2026122701` à `2026122702` :

```bash
cd ~/memo-reseau
sed -i 's/2026122701/2026122702/' dns/memo.lab.zone
sleep 8                                          # reload 5s : CoreDNS relit la zone
docker compose exec outils dig +short api.memo.lab
docker compose logs --tail 5 dns                 # la zone a été relue
```

Trois réponses à reconnaître au premier coup d'œil, gardées dans `dns.txt` :

```bash
{
  echo "== un nom qui existe";        docker compose exec -T outils dig @10.10.1.53 www.memo.lab | grep -E "status|IN"
  echo "== un nom qui n'existe pas";  docker compose exec -T outils dig @10.10.1.53 inconnu.memo.lab | grep status
  echo "== un serveur muet";          docker compose exec -T outils dig @10.10.1.99 +time=2 +tries=1 www.memo.lab | grep -i "timed out"
} | tee dns.txt
```

Retiens la différence : avec `NXDOMAIN`, le DNS **marche** et te dit que le nom n'existe pas ; avec un délai dépassé, **personne** ne t'a répondu. Ce ne sont pas du tout les mêmes pistes de dépannage.
