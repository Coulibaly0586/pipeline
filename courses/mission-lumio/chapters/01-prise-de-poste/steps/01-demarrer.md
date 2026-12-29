---
title: Mémo, tel qu'en production
points: 40
checks:
  - name: "Mémo tourne dans le projet Compose de ~/lumio"
    run: |-
      docker compose ps --format '{{.Service}} {{.State}}' | grep -cx 'memo running'
    expect:
      equals: "1"
  - name: "En version 2.1.0, celle de la production"
    run: |-
      curl -s http://127.0.0.1:8096/sante | python3 -c "import json, sys; print(json.load(sys.stdin)['version'])"
    expect:
      equals: "2.1.0"
  - name: "Avec les notes des clients (au moins 6)"
    run: |-
      curl -s http://127.0.0.1:8096/notes | python3 -c "import json, sys; print(len(json.load(sys.stdin)))"
    expect:
      gt: 5
hints:
  - "La version vient du fichier .env (MEMO_VERSION) : docker compose le lit tout seul, s'il est dans le même dossier."
  - "Mémo met quelques secondes à démarrer : la boucle until attend qu'il réponde."
---

Inès t'envoie le code de Mémo et la configuration du serveur. Récupère-les dans `~/lumio` :

```bash
mkdir -p ~/lumio && cd ~/lumio
git clone --depth 1 --filter=blob:none --sparse https://github.com/Coulibaly0586/pipeline.git /tmp/pipeline
git -C /tmp/pipeline sparse-checkout set projets/obs-memo
cp -r /tmp/pipeline/projets/obs-memo app && rm -rf /tmp/pipeline
```

Le `compose.yaml` de production (`~/lumio/compose.yaml`) :

```yaml
services:
  memo:
    build: ./app
    image: lumio-memo:${MEMO_VERSION}
    environment:
      MEMO_VERSION: ${MEMO_VERSION}
    volumes:
      - memo_data:/app/data
    ports:
      - "127.0.0.1:8096:8080"
    restart: unless-stopped

volumes:
  memo_data:
```

La version déployée est dans `~/lumio/.env` : on déploie une version en changeant cette ligne.

```text
MEMO_VERSION=2.1.0
```

Démarre-le, puis recrée les notes des clients (en production, elles sont déjà là) :

```bash
cd ~/lumio
docker compose up -d --build
until curl -sf -o /dev/null http://127.0.0.1:8096/sante; do sleep 2; done
for note in "Devis Lefèvre à relancer" "Livraison des cartons mardi" "Mot de passe du wifi client à changer" \
            "Inventaire du stock avant vendredi" "Appeler le comptable" "Préparer les étiquettes de Noël"; do
  curl -s -o /dev/null -X POST -d "{\"texte\": \"$note\"}" http://127.0.0.1:8096/notes
done
curl -s http://127.0.0.1:8096/notes | python3 -m json.tool
```
