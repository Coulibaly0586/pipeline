---
title: L'alerte sonne, l'incident est déclaré
points: 35
checks:
  - name: "incident/journal.md déclare l'incident : titre, gravité, rôles, début"
    run: |-
      for champ in "^# Incident" "^Gravité : SEV[123]" "^Commandant : .+" "^Scribe : .+" "^Début : "; do grep -qE "$champ" incident/journal.md || echo "manque : $champ"; done; echo "fin"
    expect:
      equals: "fin"
  - name: "L'alerte MemoErreurs de cet incident a sonné à l'astreinte, moins de 10 minutes autour du début déclaré"
    run: |-
      python3 -c "
      import json, re
      from datetime import datetime
      d = re.search(r'^Début : (\d{4}-\d\d-\d\d \d\d:\d\d)', open('incident/journal.md').read(), re.M).group(1)
      debut = datetime.strptime(d, '%Y-%m-%d %H:%M')
      recus = [datetime.strptime(x['recu'], '%Y-%m-%dT%H:%M:%SZ') for x in map(json.loads, open('bipeur/notifications.jsonl')) if x['alerte'] == 'MemoErreurs' and x['canal'] == 'astreinte' and x['statut'] == 'firing']
      print(any(abs((r - debut).total_seconds()) <= 600 for r in recus))"
    expect:
      equals: "True"
hints:
  - "La panne tourne quelques minutes en arrière-plan : l'alerte arrive au bout d'environ 45 secondes."
  - "Les heures de la chronologie : date -u +%H:%M (en UTC, comme les notifications)."
---

Une panne, lancée en arrière-plan pendant quatre minutes : tu ne sais pas encore ce qui se passe, comme en vrai.

```bash
cd ~/memo-sre
cat > panne.sh <<'EOF'
#!/usr/bin/env bash
# Une panne de quatre minutes (à ne pas lire avant d'avoir suivi la fiche !)
curl -s -o /dev/null -X POST -d '{"taux_erreur": 0.5}' http://127.0.0.1:8080/chaos
nohup ./charge.sh 240 > /dev/null 2>&1 &
echo "Une panne est en cours…"
EOF
chmod +x panne.sh
./panne.sh
```

Attends l'alerte : `tail -f bipeur/notifications.jsonl` (Ctrl+C pour sortir), ou http://localhost:9093.

Elle sonne. Tu **déclares** l'incident : ouvre `incident/journal.md`, avec l'en-tête et la première ligne de la chronologie, l'heure en UTC (`date -u +%H:%M`).

```bash
mkdir -p ~/memo-sre/incident
```

```markdown
# Incident : Mémo renvoie des erreurs

Gravité : SEV1
Commandant : Camille
Scribe : Malik
Début : 2026-12-28 14:02 UTC

## Chronologie

- 14:02 Alerte MemoErreurs reçue par l'astreinte.
- 14:04 Incident déclaré, SEV1.
```

Remplace les noms et les heures par les tiens : tu peux tenir tous les rôles à la fois, mais écris-les.
