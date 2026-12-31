---
title: Mémo, et un premier script
points: 25
checks:
  - name: "Mémo répond sur le port 8097"
    run: |-
      curl -s http://127.0.0.1:8097/sante
    expect:
      contains: '"statut": "ok"'
  - name: "outils/infos.sh est exécutable"
    run: |-
      test -x outils/infos.sh && echo exécutable
    expect:
      equals: "exécutable"
  - name: "Il affiche l'adresse de Mémo et sa santé"
    run: |-
      ./outils/infos.sh
    expect:
      matches: 'Mémo : http://127\.0\.0\.1:8097(.|\n)*Santé : .*"statut": "ok"'
hints:
  - "Permission denied ? Le script n'est pas exécutable : chmod +x outils/infos.sh"
  - "Mémo ne répond pas ? Relance la commande nohup, puis regarde memo.log."
---

Récupère Mémo (la version du cours Linux, sans aucune dépendance) et démarre-le en arrière-plan, sur le port 8097 :

```bash
mkdir -p ~/memo-bash && cd ~/memo-bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/Coulibaly0586/pipeline.git /tmp/pipeline
git -C /tmp/pipeline sparse-checkout set projets/linux-serveur
cp -r /tmp/pipeline/projets/linux-serveur app && rm -rf /tmp/pipeline
MEMO_PORT=8097 MEMO_DATA_DIR="$HOME/memo-bash/data" nohup python3 app/memo.py > memo.log 2>&1 &
sleep 1 && curl -s http://127.0.0.1:8097/sante
```

Écris ton premier script, `~/memo-bash/outils/infos.sh` :

```bash
#!/usr/bin/env bash
# infos.sh : l'état de Mémo en un coup d'œil
url="http://127.0.0.1:8097"
heure=$(date +%H:%M)

echo "[$heure] Mémo : $url"
echo "Santé : $(curl -s "$url/sante")"
```

Rends-le exécutable et lance-le :

```bash
cd ~/memo-bash
chmod +x outils/infos.sh
./outils/infos.sh
```

> Si ta machine redémarre, Mémo s'arrête : relance la ligne `nohup` depuis `~/memo-bash`.
