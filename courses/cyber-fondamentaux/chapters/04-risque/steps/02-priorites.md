---
title: Huit failles, une semaine
points: 40
checks:
  - name: "prioriser.sh classe les huit vulnérabilités dans risques/priorites.csv"
    run: |-
      tail -n +2 risques/priorites.csv | cut -d, -f1 | sort | xargs
    expect:
      equals: "V1 V2 V3 V4 V5 V6 V7 V8"
  - name: "P1, P2 et P3 suivent la règle de la clinique"
    run: |-
      python3 - <<'PY'
      import csv
      v = {x["id"]: x for x in csv.DictReader(open("vulnerabilites.csv", encoding="utf-8"))}
      def regle(x):
          e, i = x["exploitation_connue"] == "oui", x["expose_internet"] == "oui"
          return "P1" if e and i else "P2" if (e or i) and float(x["cvss"]) >= 7 else "P3"
      r = {x["id"]: x["priorite"] for x in csv.DictReader(open("risques/priorites.csv", encoding="utf-8"))}
      faux = [k for k in v if r.get(k) != regle(v[k])]
      print("règle respectée" if not faux else "à revoir : " + " ".join(faux))
      PY
    expect:
      equals: "règle respectée"
  - name: "Le script s'adapte à une autre liste (il ne recopie pas des réponses)"
    run: |-
      t=$(mktemp); printf 'id,machine,probleme,cvss,exploitation_connue,expose_internet\nX1,a,b,5.0,oui,oui\nX2,a,b,10.0,non,non\nX3,a,b,7.0,non,oui\nX4,a,b,6.9,oui,non\n' > "$t"; bash prioriser.sh "$t" | tail -n +2 | sort | xargs; rm -f "$t"
    expect:
      equals: "X1,P1 X2,P3 X3,P2 X4,P3"
hints:
  - "awk -F, lit un CSV : $4 est le CVSS, $5 l'exploitation connue, $6 l'exposition. NR == 1 est la ligne d'en-tête."
  - "Dans awk : if ($5 == \"oui\" && $6 == \"oui\") p = \"P1\"; else if (($5 == \"oui\" || $6 == \"oui\") && $4 >= 7) p = \"P2\"; else p = \"P3\""
  - "Le script affiche le résultat ; c'est toi qui l'envoies dans risques/priorites.csv avec >."
---

Un scanner a trouvé huit failles (fictives), et l'équipe ne pourra en corriger que deux ou trois cette semaine.

```bash
cd ~/cyber-akwaba
(head -n 1 vulnerabilites.csv; tail -n +2 vulnerabilites.csv | sort -t, -k4 -rn) | column -s, -t
```

Triée par CVSS, la première est `V1`, à 9,8 : un serveur de test, invisible depuis Internet, que personne n'attaque. Pendant ce temps, le VPN (`V2`, 7,5) est exposé **et** la faille est exploitée en ce moment.

La clinique adopte donc cette règle :

| Priorité | Condition | Délai |
|---|---|---|
| **P1** | exploitation connue **et** exposée à Internet | 48 heures |
| **P2** | l'une des deux, **et** CVSS d'au moins 7 | 2 semaines |
| **P3** | tout le reste | prochain entretien |

**À toi** : écris `prioriser.sh`, qui reçoit la liste en argument et affiche un CSV `id,priorite`, avec cet en-tête. Puis garde le résultat :

```bash
cd ~/cyber-akwaba
bash prioriser.sh vulnerabilites.csv | tee risques/priorites.csv
```

> Une règle simple, écrite et appliquée à tout le monde vaut mieux qu'une discussion par faille. Elle n'est pas parfaite : si le serveur de test contenait une copie des vrais patients, `V1` deviendrait urgente. C'est pour cela qu'une machine s'inventorie avec **ce qu'elle contient**.
