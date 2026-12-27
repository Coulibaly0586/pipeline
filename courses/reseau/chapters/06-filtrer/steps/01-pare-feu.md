---
title: Seul le proxy joint Mémo
points: 40
checks:
  - name: "intrus ne joint plus Mémo : les paquets sont jetés (timeout)"
    run: |-
      docker compose exec -T intrus nc -zv -w 3 10.10.2.10 8080 2>&1 || true
    expect:
      contains: "timed out"
  - name: "Le proxy, lui, sert toujours Mémo en HTTPS"
    run: |-
      docker compose exec -T outils curl -s --cacert /certs/ca.crt https://www.memo.lab/sante
    expect:
      contains: '"statut": "ok"'
  - name: "Les règles de Mémo laissent passer la boucle locale et le seul proxy"
    run: |-
      docker run --rm --network container:"$(docker compose ps -q memo)" --cap-add NET_ADMIN nicolaka/netshoot:v0.17 nft list table inet filtre | grep -cE 'iif "lo" accept|ip saddr 10.10.2.2 accept'
    expect:
      equals: "2"
  - name: "Mémo reste en bonne santé (son healthcheck passe par 127.0.0.1)"
    run: |-
      docker inspect -f '{{.State.Health.Status}}' "$(docker compose ps -q memo)"
    expect:
      equals: "healthy"
hints:
  - "Sans iif \"lo\" accept, le healthcheck de Mémo (sur 127.0.0.1:8080) est jeté : Mémo passe unhealthy."
  - "Les règles disparaissent au redémarrage de Mémo : relance ./pare-feu/appliquer.sh memo."
---

Un intrus dans le réseau `back`. Ajoute-le à `compose.yaml`, avant `networks:` en fin de fichier :

```yaml
  intrus:
    image: nicolaka/netshoot:v0.17
    command: ["sleep", "infinity"]
    networks:
      back:
        ipv4_address: 10.10.2.66
    restart: unless-stopped
```

```bash
cd ~/memo-reseau
docker compose up -d intrus
docker compose exec intrus curl -s http://10.10.2.10:8080/sante       # il passe : rien ne l'en empêche
```

Les règles de Mémo, `pare-feu/memo.nft`. Les deux premières lignes rendent le fichier rejouable : la table est créée si elle manque, puis supprimée, puis réécrite en entier.

```bash
mkdir -p pare-feu
```

```text
table inet filtre
delete table inet filtre

table inet filtre {
  chain entree {
    type filter hook input priority 0; policy accept;
    iif "lo" accept
    ct state established,related accept
    tcp dport 8080 ip saddr 10.10.2.2 accept
    tcp dport 8080 drop
  }
}
```

Un petit script, `pare-feu/appliquer.sh`, charge les règles d'un service dans son espace réseau :

```bash
cat > pare-feu/appliquer.sh <<'EOF'
#!/usr/bin/env bash
# Charge pare-feu/<service>.nft dans l'espace réseau du conteneur <service>.
# Les règles vivent en mémoire : à relancer si le conteneur redémarre.
set -euo pipefail
cd "$(dirname "$0")/.."
docker run --rm -i --network container:"$(docker compose ps -q "$1")" --cap-add NET_ADMIN \
  nicolaka/netshoot:v0.17 nft -f - < "pare-feu/$1.nft"
EOF
chmod +x pare-feu/appliquer.sh
./pare-feu/appliquer.sh memo
```

```bash
docker compose exec intrus nc -zv -w 3 10.10.2.10 8080                       # timed out : jeté
docker compose exec outils curl -s --cacert /certs/ca.crt https://www.memo.lab/sante
sleep 12
docker compose ps memo                                                       # healthy
```
