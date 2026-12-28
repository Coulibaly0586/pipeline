---
title: Atténuer, communiquer, clore
points: 45
checks:
  - name: "La chronologie compte au moins cinq faits horodatés"
    run: |-
      grep -cE '^- [0-2][0-9]:[0-5][0-9] ' incident/journal.md
    expect:
      gt: 4
  - name: "La dernière notification de MemoErreurs est sa résolution"
    run: |-
      python3 -c "import json; n=[x for x in map(json.loads, open('bipeur/notifications.jsonl')) if x['alerte'] == 'MemoErreurs']; print(n[-1]['statut'])"
    expect:
      equals: "resolved"
  - name: "incident/etat.md informe les utilisateurs : impact, action, prochaine mise à jour"
    run: |-
      for champ in "^Impact : " "^Ce que nous faisons : " "^Prochaine mise à jour : "; do grep -qE "$champ" incident/etat.md || echo "manque : $champ"; done; echo "fin"
    expect:
      equals: "fin"
  - name: "Le journal note la fin de l'incident"
    run: |-
      grep -cE '^Fin : ' incident/journal.md
    expect:
      equals: "1"
hints:
  - "La fiche runbooks/memo-erreurs.md : diagnostic, puis remédiation."
  - "La résolution arrive environ 30 secondes après le retour à la normale, s'il y a du trafic."
---

Pendant l'incident, trois choses en parallèle.

**Opérations** : suis la fiche `runbooks/memo-erreurs.md`. Le diagnostic montre le mode chaos actif ; la remédiation l'arrête.

```bash
cd ~/memo-sre
curl -s http://127.0.0.1:8080/chaos
curl -s -X POST -d '{}' http://127.0.0.1:8080/chaos
```

**Communication** : un message d'état pour les utilisateurs, `incident/etat.md`, court et sans jargon.

```markdown
# Mémo : erreurs à l'enregistrement et à la lecture des notes

Impact : une partie des lectures et des enregistrements de notes échoue depuis 14:02.
Ce que nous faisons : la cause est identifiée, une correction est en cours de déploiement.
Prochaine mise à jour : 14:30, ou plus tôt si la situation change.
```

**Scribe** : chaque fait, dans la chronologie du journal, avec l'heure (`date -u +%H:%M`) : l'hypothèse, l'action, son effet, la résolution de l'alerte.

Quand l'alerte est résolue (le bipeur reçoit `resolved`), **clos** l'incident : une dernière ligne de chronologie, et la ligne `Fin :` dans l'en-tête, sous `Début :`.

```bash
tail -n 3 bipeur/notifications.jsonl
sed -i "s/^Début : .*/&\nFin : $(date -u '+%Y-%m-%d %H:%M') UTC/" incident/journal.md
```
