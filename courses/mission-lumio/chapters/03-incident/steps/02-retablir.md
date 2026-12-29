---
title: Rétablir, sans rien perdre
points: 50
checks:
  - name: "Mémo est revenu en 2.1.0"
    run: |-
      curl -s http://127.0.0.1:8096/sante | python3 -c "import json, sys; print(json.load(sys.stdin)['version'])"
    expect:
      equals: "2.1.0"
  - name: "Il lit ses notes sur le volume (/app/data)"
    run: |-
      docker compose exec -T memo printenv MEMO_DATA_DIR
    expect:
      equals: "/app/data"
  - name: "Toutes les notes sont là : celles d'avant, et celles de ce matin, sans doublon"
    run: |-
      curl -s http://127.0.0.1:8096/notes | python3 -c "import json, sys; t = [n['texte'] for n in json.load(sys.stdin)]; i = [n['texte'] for n in json.load(open('livrables/notes-incident.json'))]; print('complet' if len(t) >= 6 + len(i) and set(i) <= set(t) and len(t) == len(set(t)) else f'{len(t)} notes, manquantes : {sorted(set(i) - set(t))}')"
    expect:
      equals: "complet"
  - name: "L'alerte MemoNotesDisparues ne sonne plus"
    run: |-
      curl -s http://127.0.0.1:9096/api/v1/rules | python3 -c "import json, sys; print([r['state'] for g in json.load(sys.stdin)['data']['groups'] for r in g['rules'] if r['name'] == 'MemoNotesDisparues'])"
    expect:
      equals: "['inactive']"
hints:
  - "Revenir à la 2.1.0 : la version est dans .env, et l'image lumio-memo:2.1.0 existe toujours."
  - "Attention à --build : le Dockerfile est maintenant celui de la 2.2.0. Reconstruire donnerait une image 2.2.0 étiquetée 2.1.0."
  - "Remettre les notes de ce matin : POST /notes, une par une, depuis livrables/notes-incident.json."
---

Les notes de ce matin sont à l'abri : rétablis le service.

1. reviens à la **2.1.0**, la dernière version saine, par le même chemin qu'un déploiement normal ;
2. vérifie que les six notes d'avant sont revenues : elles n'avaient jamais quitté le volume ;
3. remets dans Mémo les deux notes écrites pendant l'incident ;
4. vérifie que l'alerte retombe, et **note tout dans la main courante**, jusqu'à la fin de l'incident.

```bash
cd ~/lumio
curl -s http://127.0.0.1:8096/sante
curl -s http://127.0.0.1:8096/notes | python3 -m json.tool
```

Préviens Inès (une ligne dans la main courante suffit ici) : le service est rétabli, la cause reste à corriger.
