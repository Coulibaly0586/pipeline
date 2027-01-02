---
title: Les patients doivent-ils savoir ?
points: 40
checks:
  - name: "cadre/violation.txt donne la bonne date limite de notification"
    run: |-
      python3 - <<'PY'
      import datetime as d
      f = {k.strip(): v.strip() for k, _, v in (l.partition(":") for l in open("cadre/violation.txt", encoding="utf-8"))}
      limite = d.datetime(2026, 9, 14, 9, 30) + d.timedelta(hours=72)
      print("juste" if f["limite_notification"] == limite.strftime("%Y-%m-%d %H:%M") else "à recalculer")
      PY
    expect:
      equals: "juste"
  - name: "L'autorité, la sensibilité des données et l'information des patients sont tranchées"
    run: |-
      python3 - <<'PY'
      f = {k.strip(): v.strip().lower() for k, _, v in (l.partition(":") for l in open("cadre/violation.txt", encoding="utf-8"))}
      print(f["autorite"], f["donnees_sensibles"], f["informer_patients"])
      PY
    expect:
      equals: "cnil oui oui"
  - name: "cadre/message-patients.md a les quatre parties attendues"
    run: |-
      grep -cE "^## (Ce qui s'est passé|Les données concernées|Ce que nous faisons|Ce que vous pouvez faire)$" cadre/message-patients.md
    expect:
      equals: "4"
  - name: "Il est lisible par tous : 80 à 350 mots, sans mot de passe ni jargon, avec un contact"
    run: |-
      python3 - <<'PY'
      import re
      t = open("cadre/message-patients.md", encoding="utf-8").read()
      jargon = re.findall(r"akwaba2024|\bHTTP\b|force brute|brute.?force|\bIP\b|exfiltr|\b401\b|/export", t, flags=re.I)
      contact = re.search(r"@|\d\d[ .]?\d\d[ .]?\d\d", t)
      print("longueur ok" if 80 <= len(t.split()) <= 350 else f"{len(t.split())} mots", "| clair" if not jargon else f"| à reformuler : {jargon}", "| contact" if contact else "| contact absent")
      PY
    expect:
      equals: "longueur ok | clair | contact"
hints:
  - "Les 72 heures partent du moment où la clinique a pris connaissance de la fuite, pas de celui de l'attaque. Les week-ends et la nuit comptent."
  - "Écris pour un patient inquiet : pas de sigle, pas de détail technique utile à un autre attaquant."
---

Le fichier volé contient des prénoms, des téléphones et des **motifs de consultation**, dont certains très intimes. Suppose qu'il contienne aussi les patients du cabinet que la clinique possède à **Lyon** : le RGPD s'applique pour eux.

Les faits : l'attaque a eu lieu le lundi 14 septembre 2026 à 2 h 35. Tu l'as découverte et signalée à la directrice le même jour, à **9 h 30**.

**À toi**, d'abord les décisions, dans `cadre/violation.txt` :

```text
connue_le: 2026-09-14 09:30
limite_notification: AAAA-MM-JJ HH:MM
autorite: 
donnees_sensibles: oui ou non
informer_patients: oui ou non
```

Puis le message aux patients, dans `cadre/message-patients.md`, en quatre parties : `## Ce qui s'est passé`, `## Les données concernées`, `## Ce que nous faisons`, `## Ce que vous pouvez faire`.

Trois conseils pour l'écrire :

- **dis la vérité**, y compris ce que tu ne sais pas encore. Minimiser se retourne presque toujours contre l'organisation ;
- donne un conseil **utile** : ici, se méfier d'un appel ou d'un message qui citerait leur motif de consultation ;
- ne promets pas ce que tu ne contrôles pas. « Vos données ne seront pas diffusées », personne ne peut le garantir.
