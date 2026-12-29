---
title: La 2.2.0, déployée correctement
points: 50
checks:
  - name: "Mémo tourne en 2.2.0"
    run: |-
      curl -s http://127.0.0.1:8096/sante | python3 -c "import json, sys; print(json.load(sys.stdin)['version'])"
    expect:
      equals: "2.2.0"
  - name: "Son dossier de données est le volume (un point de montage)"
    run: |-
      docker compose exec -T memo python3 -c "import os; print(os.path.ismount(os.environ['MEMO_DATA_DIR']))"
    expect:
      equals: "True"
  - name: "Le chemin des données est fixé par la production (compose.yaml), pas par l'image"
    run: |-
      docker compose config --format json | python3 -c "import json, sys; s = json.load(sys.stdin)['services']['memo']; d = (s.get('environment') or {}).get('MEMO_DATA_DIR'); m = [v['target'] for v in s.get('volumes', []) if v.get('source') == 'memo_data']; print('fixé' if d and d in m else f'MEMO_DATA_DIR={d}, volume sur {m}')"
    expect:
      equals: "fixé"
  - name: "Toutes les notes sont toujours là"
    run: |-
      curl -s http://127.0.0.1:8096/notes | python3 -c "import json, sys; t = [n['texte'] for n in json.load(sys.stdin)]; i = [n['texte'] for n in json.load(open('livrables/notes-incident.json'))]; print('complet' if len(t) >= 6 + len(i) and set(i) <= set(t) else f'{len(t)} notes')"
    expect:
      equals: "complet"
hints:
  - "Les deux solutions sont bonnes : MEMO_DATA_DIR: /app/data dans environment, ou le volume monté sur /var/lib/memo (avec MEMO_DATA_DIR écrit dans compose.yaml)."
  - "Cette fois, l'image 2.2.0 doit être reconstruite depuis le Dockerfile de la 2.2.0 : docker compose up -d --build."
---

Fixe le chemin des données **dans le `compose.yaml`**, de façon que le dossier où Mémo écrit et le point de montage du volume soient décidés au même endroit. Puis redéploie la **2.2.0**, par le chemin normal (`.env`).

Avant le déploiement, note dans la main courante l'heure et ce que tu changes. Après, vérifie :

```bash
cd ~/lumio
docker compose exec memo printenv MEMO_DATA_DIR
docker compose exec memo python3 -c "import os; print(os.path.ismount(os.environ['MEMO_DATA_DIR']))"
curl -s http://127.0.0.1:8096/notes | python3 -c "import json, sys; print(len(json.load(sys.stdin)), 'notes')"
```

Et dans Prometheus : `MemoNotesDisparues` reste inactive.
