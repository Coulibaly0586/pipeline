---
title: Une panne, couche par couche
points: 40
checks:
  - name: "www.memo.lab est de nouveau un alias du proxy"
    run: |-
      docker compose exec -T outils dig +short www.memo.lab | tr '\n' ' '
    expect:
      equals: "proxy.memo.lab. 10.10.1.10 "
  - name: "https://www.memo.lab répond de nouveau"
    run: |-
      docker compose exec -T outils curl -s -m 5 --cacert /certs/ca.crt https://www.memo.lab/sante
    expect:
      contains: '"statut": "ok"'
  - name: "Le pare-feu de Mémo est de nouveau en place"
    run: |-
      docker compose exec -T intrus nc -zv -w 3 10.10.2.10 8080 2>&1 || true
    expect:
      contains: "timed out"
  - name: "rapports/depannage.txt nomme les deux couches en cause (DNS, pare-feu)"
    run: |-
      echo "$(grep -ci dns rapports/depannage.txt) $(grep -ciE 'pare-feu|nft' rapports/depannage.txt)" | awk '{print ($1 > 0 && $2 > 0) ? "les deux" : "incomplet"}'
    expect:
      equals: "les deux"
hints:
  - "Commence par dig www.memo.lab : la bonne adresse est 10.10.1.10, par l'alias proxy."
  - "Après avoir corrigé la zone, augmente le numéro de série, sinon CoreDNS garde la version cassée."
  - "Mémo a redémarré : qu'est-il arrivé aux règles posées dans son espace réseau ?"
---

Lance la panne, **sans lire le script** : c'est le jeu.

```bash
cd ~/memo-reseau
cat > panne.sh <<'EOF'
#!/usr/bin/env bash
python3 - <<'PY'
import re
p = "dns/memo.lab.zone"
s = open(p, encoding="utf-8").read()
s = s.replace("www     IN CNAME proxy", "www     IN A    10.10.1.99")
s = re.sub(r"(admin\.memo\.lab\. )(\d+)", lambda m: m.group(1) + str(int(m.group(2)) + 1), s)
open(p, "w", encoding="utf-8").write(s)
PY
docker compose restart memo > /dev/null 2>&1
sleep 8
echo "Quelque chose ne va plus."
EOF
bash panne.sh
```

Deux symptômes sont signalés :

1. les utilisateurs n'arrivent plus sur `https://www.memo.lab` ;
2. l'équipe sécurité voit des connexions directes de `intrus` vers Mémo.

Mène l'enquête **couche par couche**, avec les outils du cours (`dig`, `nc -zv`, `curl -v`, `openssl s_client`, `nft list ruleset` dans l'espace réseau de Mémo). Répare, puis écris ce que tu as trouvé dans `rapports/depannage.txt`, par exemple :

```text
Symptôme 1 : https://www.memo.lab ne répond plus (curl : la connexion échoue).
  nom : dig www.memo.lab donne 10.10.1.99 au lieu de 10.10.1.10 → cause trouvée (DNS).
  Correction : www redevient un CNAME vers proxy dans la zone, numéro de série augmenté.
Symptôme 2 : intrus joint Mémo sur le port 8080.
  port : nc -zv depuis intrus → succeeded ; nft list ruleset dans l'espace de Mémo → vide.
  Cause : Mémo a redémarré, ses règles de pare-feu (en mémoire) ont disparu.
  Correction : ./pare-feu/appliquer.sh memo. À terme : filtrer sur l'hôte ou par NetworkPolicy.
```

```bash
mkdir -p rapports
```
