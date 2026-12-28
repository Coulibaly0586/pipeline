---
title: Le processus de Mémo plante
points: 40
checks:
  - name: "Mémo a été redémarré par Docker au moins une fois"
    run: |-
      docker inspect -f '{{.RestartCount}}' "$(docker compose ps -q memo)"
    expect:
      gt: 0
  - name: "Il répond de nouveau"
    run: |-
      curl -s http://127.0.0.1:8080/sante
    expect:
      contains: '"statut": "ok"'
  - name: "experiences/plantage.md a ses quatre parties, et une mesure en secondes"
    run: |-
      for s in "Hypothèse" "Méthode" "Résultat" "Conclusion"; do grep -qE "^## $s$" experiences/plantage.md || echo "manque : $s"; done; grep -qE '[0-9]+ ?s\b|[0-9]+ secondes' experiences/plantage.md || echo "pas de mesure"; echo "fin"
    expect:
      equals: "fin"
  - name: "Le plantage, trop court, n'a pas réveillé l'astreinte"
    run: |-
      python3 -c "import json; print([x['canal'] for x in map(json.loads, open('bipeur/notifications.jsonl')) if x['alerte'] == 'MemoInjoignable' and x['statut'] == 'firing'])"
    expect:
      equals: "[]"
hints:
  - "sh -c 'kill 1' dans le conteneur arrête son processus principal (kill est une commande du shell, l'image n'a pas procps) : Docker le relance."
  - "docker compose stop, lui, est un arrêt voulu : Docker ne relance pas."
---

L'hypothèse, écrite **avant** l'expérience : « si le processus de Mémo plante, Docker le relance en moins de 10 secondes ; aucune alerte ne sonne ».

La méthode : un client qui interroge Mémo chaque seconde et note les échecs, pendant qu'on tue le processus.

```bash
cd ~/memo-sre && mkdir -p experiences
(for i in $(seq 1 30); do
   curl -s -m 1 -o /dev/null -w "$(date -u +%T) %{http_code}\n" http://127.0.0.1:8080/sante || echo "$(date -u +%T) échec"
   sleep 1
 done) > experiences/mesures.txt &
sleep 3
docker compose exec memo sh -c 'kill 1'   # le processus principal reçoit SIGTERM et s'arrête
wait
grep -vc " 200" experiences/mesures.txt   # le nombre de secondes sans réponse
docker inspect -f '{{.RestartCount}}' "$(docker compose ps -q memo)"
```

Le compte rendu, `experiences/plantage.md`, avec **ta** mesure :

```markdown
# Expérience : le processus de Mémo plante

## Hypothèse
Si le processus de Mémo plante, Docker le relance en moins de 10 secondes, et aucune alerte ne sonne.

## Méthode
Un client interroge /sante chaque seconde pendant 30 secondes ; au bout de 3 secondes, kill 1 dans le conteneur.

## Résultat
2 secondes sans réponse, puis Mémo répond de nouveau. RestartCount passe à 1. Aucune notification.

## Conclusion
L'hypothèse tient. Mais un Mémo qui planterait souvent passerait inaperçu : à ajouter, une alerte sur les redémarrages répétés.
```
