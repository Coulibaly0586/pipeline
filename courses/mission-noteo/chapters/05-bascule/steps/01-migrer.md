---
title: Les notes déménagent
points: 50
checks:
  - name: "L'ancien Mémo est arrêté, mais conservé"
    run: |-
      docker compose -f ancien/compose.yaml ps -a --format '{{.Service}} {{.State}}'
    expect:
      equals: "memo exited"
  - name: "L'export livrables/notes-export.json contient les notes des clients"
    run: |-
      python3 -c "import json; print(len(json.load(open('livrables/notes-export.json'))))"
    expect:
      gt: 5
  - name: "Le cluster sert exactement les mêmes notes que l'export, dans le même ordre"
    run: |-
      curl -s http://127.0.0.1:8095/notes | python3 -c "import json, sys; nouveau = [n['texte'] for n in json.load(sys.stdin)]; ancien = [n['texte'] for n in json.load(open('livrables/notes-export.json'))]; print('identiques' if nouveau == ancien else f'{len(nouveau)} notes contre {len(ancien)}')"
    expect:
      equals: "identiques"
hints:
  - "docker cp (et docker compose cp) fonctionne aussi sur un conteneur arrêté."
  - "kubectl cp a besoin de tar dans le conteneur : l'image de Mémo l'a. La cible : noteo/<pod>:/app/data/notes.json"
  - "Mémo relit le fichier à chaque requête : pas besoin de le redémarrer après l'import."
---

Fais la bascule des données, **dans l'ordre** de la théorie :

1. arrête l'ancien Mémo (sans supprimer son conteneur ni son volume) ;
2. exporte ses notes dans `livrables/notes-export.json` ;
3. importe-les dans le Mémo du cluster (son fichier est `/app/data/notes.json`, sur le volume) ;
4. vérifie : même nombre, même contenu.

Pour la vérification finale :

```bash
cd ~/noteo
python3 -c "import json; print(len(json.load(open('livrables/notes-export.json'))), 'notes exportées')"
curl -s http://127.0.0.1:8095/notes | python3 -c "import json, sys; print(len(json.load(sys.stdin)), 'notes sur le cluster')"
```

Garde l'export : c'est ta preuve, et ton filet de sécurité.
