---
title: Écrire l'état des lieux
points: 60
checks:
  - name: "livrables/etat-des-lieux.md a ses cinq sections"
    run: |-
      grep -cE '^## (Composants|Données|Configuration|Exposition|Risques de la migration)$' livrables/etat-des-lieux.md
    expect:
      equals: "5"
  - name: "Il dit où sont les données (/app/data, le volume) et combien de notes"
    run: |-
      f=livrables/etat-des-lieux.md; echo "$(grep -c '/app/data' $f) $(grep -ciE 'volume' $f) $(grep -cE '[0-9]+ notes' $f)" | awk '{print ($1 > 0 && $2 > 0 && $3 > 0) ? "oui" : "non"}'
    expect:
      equals: "oui"
  - name: "Il note la configuration (MEMO_VERSION) et l'exposition (port 8080, /sante)"
    run: |-
      f=livrables/etat-des-lieux.md; echo "$(grep -c 'MEMO_VERSION' $f) $(grep -c '8080' $f) $(grep -c '/sante' $f)" | awk '{print ($1 > 0 && $2 > 0 && $3 > 0) ? "oui" : "non"}'
    expect:
      equals: "oui"
  - name: "Il liste au moins trois risques"
    run: |-
      sed -n '/^## Risques de la migration$/,/^## /p' livrables/etat-des-lieux.md | grep -cE '^[-*] '
    expect:
      gt: 2
hints:
  - "docker compose -f ancien/compose.yaml config montre la configuration complète, valeurs par défaut comprises."
  - "Le Dockerfile de ancien/app dit avec quel utilisateur tourne Mémo, et où il range ses données."
  - "Un risque se formule avec sa conséquence : « l'utilisateur du conteneur n'a pas le droit d'écrire dans le nouveau volume : Mémo ne pourrait plus enregistrer de notes »."
---

Écris l'état des lieux dans `livrables/etat-des-lieux.md`, avec ces cinq sections, dans cet ordre :

- `## Composants` : les conteneurs, l'image et comment elle est construite ;
- `## Données` : où elles sont (chemin, volume), combien (« 6 notes »), et à qui elles appartiennent dans le conteneur ;
- `## Configuration` : les variables d'environnement et leurs valeurs ;
- `## Exposition` : le port, l'adresse d'écoute, la sonde de santé ;
- `## Risques de la migration` : une liste, avec pour chaque risque sa conséquence.

Pour le remplir, regarde l'existant **sans le modifier** :

```bash
cd ~/noteo && mkdir -p livrables
docker compose -f ancien/compose.yaml config
cat ancien/app/Dockerfile
docker compose -f ancien/compose.yaml exec memo ls -l /app/data
docker compose -f ancien/compose.yaml exec memo id
curl -s http://127.0.0.1:8080/sante
docker volume ls | grep memo
```

C'est le document que Camille lira avant de valider la suite : factuel, court, et sans oublier les risques.
