---
title: Faire tourner l'existant
points: 40
checks:
  - name: "L'ancien Mémo a tourné avec son compose.yaml d'origine (projet ancien)"
    run: |-
      docker compose -f ancien/compose.yaml ps -a --format '{{.Service}}' | grep -cx memo
    expect:
      equals: "1"
  - name: "Ses notes sont dans le volume ancien_memo_data : au moins 6 notes de clients"
    run: |-
      docker run --rm -v ancien_memo_data:/app/data --entrypoint python3 ancien-memo -c "import json; print(len(json.load(open('/app/data/notes.json'))))"
    expect:
      gt: 5
hints:
  - "Le projet Compose porte le nom du dossier : ancien. Son volume s'appelle donc ancien_memo_data, et son image ancien-memo."
  - "Les notes sont dans /app/data/notes.json, dans le conteneur : docker compose -f ancien/compose.yaml exec memo cat /app/data/notes.json"
---

L'équipe précédente a laissé le code de Mémo et le `compose.yaml` du serveur. Récupère-les dans `~/noteo/ancien` :

```bash
mkdir -p ~/noteo && cd ~/noteo
git clone --depth 1 --filter=blob:none --sparse https://github.com/Coulibaly0586/pipeline.git /tmp/pipeline
git -C /tmp/pipeline sparse-checkout set projets/obs-memo
mkdir -p ancien && cp -r /tmp/pipeline/projets/obs-memo ancien/app && rm -rf /tmp/pipeline
```

Le `compose.yaml` de production, tel qu'il tourne sur le vieux serveur (`ancien/compose.yaml`) :

```yaml
services:
  memo:
    build: ./app
    environment:
      MEMO_VERSION: 2.0.0
    volumes:
      - memo_data:/app/data
    ports:
      - "127.0.0.1:8080:8080"
    restart: unless-stopped

volumes:
  memo_data:
```

Démarre-le, puis remets en place les notes des clients (en production, elles sont déjà là : ici, un petit script les recrée) :

```bash
cd ~/noteo
docker compose -f ancien/compose.yaml up -d --build
until curl -sf -o /dev/null http://127.0.0.1:8080/sante; do sleep 2; done
for note in "Relancer le devis Dupont" "Réunion produit jeudi 10 h" "Idée : export PDF des notes" \
            "Commander des badges pour le salon" "Rappeler le support de la banque" "Bilan du trimestre à préparer"; do
  curl -s -o /dev/null -X POST -d "{\"texte\": \"$note\"}" http://127.0.0.1:8080/notes
done
curl -s http://127.0.0.1:8080/notes | python3 -m json.tool
```

Ces six notes sont la **production** : il faudra toutes les retrouver sur le cluster.
