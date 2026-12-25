---
title: Vérifier les adresses d'écoute
points: 30
checks:
  - name: "Mémo n'écoute que sur la boucle locale"
    run: |-
      ss -ltnH 'sport = :8080' | awk '{print $4}' | sort -u | paste -sd' '
    expect:
      equals: "127.0.0.1:8080"
  - name: "rapports/ecoute.txt recense les ports ouverts du serveur"
    run: |-
      grep -cE ':(22|80|8080)\b' rapports/ecoute.txt
    expect:
      gt: 2
hints:
  - "ss -ltn : l = sockets en écoute, t = TCP, n = numéros plutôt que noms. -p montre le programme (avec sudo)."
---

Fais l'état des lieux de ce qui écoute sur le serveur :

```bash
sudo ss -ltnp | tee ~/serveur/rapports/ecoute.txt
```

Lis la 4e colonne :

| Adresse | Joignable depuis |
|---|---|
| `127.0.0.1:8080` | la machine elle-même uniquement (Mémo) |
| `0.0.0.0:80`, `[::]:80` | toutes les interfaces, IPv4 et IPv6 (nginx) |
| `0.0.0.0:22` | toutes les interfaces (SSH) |

Essaie de joindre Mémo par l'adresse réseau de la machine : c'est refusé, même si le pare-feu était coupé.

```bash
IP=$(hostname -I | awk '{print $1}')
curl -s -m 3 "http://$IP:8080/sante" || echo "injoignable depuis le réseau : parfait"
curl -s http://127.0.0.1:8080/sante; echo
```
