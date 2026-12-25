---
title: Diagnostiquer une panne, couche par couche
points: 35
checks:
  - name: "La panne a été observée : nginx a répondu 502 pendant l'arrêt de Mémo"
    run: |-
      grep -c '" 502 ' /var/log/nginx/memo.access.log
    expect:
      gt: 0
  - name: "rapports/diagnostic.txt couvre les cinq couches"
    run: |-
      grep -cE '^== (interfaces|routes|nom|ports|http)$' rapports/diagnostic.txt
    expect:
      equals: "5"
  - name: "Mémo est revenu (la panne est réparée)"
    run: |-
      curl -s -o /dev/null -w '%{http_code}' http://localhost/sante
    expect:
      equals: "200"
hints:
  - "502 = nginx n'arrive pas à joindre l'application ; 504 = elle répond trop lentement."
---

Provoque une panne, et observe-la comme un client :

```bash
sudo systemctl stop memo
curl -s -o /dev/null -w '%{http_code}\n' http://localhost/sante      # 502
sudo tail -3 /var/log/nginx/memo.error.log                          # connect() failed (111: Connection refused)
```

Remonte les couches, et garde une trace :

```bash
cd ~/serveur
{
  echo "== interfaces"; ip -br a
  echo "== routes";     ip route
  echo "== nom";        getent hosts localhost
  echo "== ports";      ss -ltn
  echo "== http";       curl -s -o /dev/null -w 'code %{http_code} en %{time_total}s\n' http://localhost/sante
} > rapports/diagnostic.txt 2>&1
cat rapports/diagnostic.txt
```

Dans `ports`, il manque `127.0.0.1:8080` : la cause est trouvée. Répare :

```bash
sudo systemctl start memo
curl -s http://localhost/sante; echo
```
