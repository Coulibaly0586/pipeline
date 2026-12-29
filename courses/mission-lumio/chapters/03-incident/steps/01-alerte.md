---
title: L'alerte sonne
points: 50
imprevu: true
checks:
  - name: "L'alerte MemoNotesDisparues s'est déclenchée"
    run: |-
      curl -sG http://127.0.0.1:9096/api/v1/query --data-urlencode 'query=max_over_time(ALERTS{alertname="MemoNotesDisparues",alertstate="firing"}[7d])' | python3 -c "import json, sys; r = json.load(sys.stdin)['data']['result']; print('déclenchée' if r else 'jamais déclenchée')"
    expect:
      equals: "déclenchée"
  - name: "Les notes écrites pendant l'incident sont à l'abri (livrables/notes-incident.json)"
    run: |-
      python3 -c "import json; print(sorted(n['texte'] for n in json.load(open('livrables/notes-incident.json'))))"
    expect:
      equals: "['Facture Martin à envoyer avant midi', 'Nouveau client : boulangerie Robert']"
  - name: "La main courante est ouverte : au moins 3 faits horodatés"
    run: |-
      grep -cE '^- [0-9]{2}:[0-9]{2} ' livrables/main-courante.md
    expect:
      gt: 2
hints:
  - "Le Mémo 2.2.0 écrit ses notes quelque part : docker compose exec memo printenv MEMO_DATA_DIR"
  - "docker compose cp memo:<chemin>/notes.json livrables/notes-incident.json : à faire AVANT de toucher au conteneur."
  - "L'alerte attend 1 minute avant de sonner : regarde-la passer de pending à firing sur http://127.0.0.1:9096/alerts"
---

> **Inès, mardi 9 h 20 :** « Le support reçoit des appels : des clients ne voient plus leurs notes ! L'équipe de développement a mis en production la 2.2.0 ce matin. Tu es d'astreinte : je te laisse la main. Les données d'abord. »

Voici ce qui s'est passé ce matin. Rejoue-le sur ta machine : la mise en production de l'équipe de développement, puis des clients qui continuent de travailler.

```bash
cd ~/lumio
# 09:05, la mise en production de l'équipe de développement. Son ticket :
#   « Mémo 2.2.0 : les données passent dans /var/lib/memo, comme le recommande la norme FHS. »
sed -i -e 's#mkdir /app/data && chown memo /app/data#mkdir -p /app/data /var/lib/memo \&\& chown memo /app/data /var/lib/memo#' \
       -e 's#MEMO_DATA_DIR=/app/data#MEMO_DATA_DIR=/var/lib/memo#' app/Dockerfile
sed -i 's/^MEMO_VERSION=.*/MEMO_VERSION=2.2.0/' .env
docker compose up -d --build memo
# 09:10, des clients continuent d'écrire
until curl -sf -o /dev/null http://127.0.0.1:8096/sante; do sleep 2; done
for note in "Facture Martin à envoyer avant midi" "Nouveau client : boulangerie Robert"; do
  curl -s -o /dev/null -X POST -d "{\"texte\": \"$note\"}" http://127.0.0.1:8096/notes
done
```

À toi. Dans l'ordre de la théorie :

1. ouvre la main courante, `livrables/main-courante.md`, et notes-y chaque constat avec l'heure (`- HH:MM …`) ;
2. constate l'alerte et la panne (que renvoie l'API ? quelle version ?) ;
3. **mets à l'abri** les deux notes écrites pendant l'incident dans `livrables/notes-incident.json`, avant toute autre action.

> ⚠️ Ne recrée pas le conteneur avant l'étape 3 : les notes des clients de ce matin n'existent **qu'à un seul endroit**.
