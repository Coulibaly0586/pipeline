---
title: Le relais, et le choix d'une méthode
points: 35
checks:
  - name: "mfa/relais.txt montre qu'un code relayé en direct est accepté"
    run: |-
      grep -c "RÉSULTAT : l'attaquant est connecté" mfa/relais.txt
    expect:
      equals: "1"
  - name: "mfa/methodes.csv dit quelles méthodes résistent au relais"
    run: |-
      python3 - <<'PY'
      import csv
      bon = {"sms": "non", "totp": "non", "notification": "non", "notification-nombre": "non", "cle-acces": "oui", "cle-materielle": "oui"}
      r = {x["methode"]: x["resiste"] for x in csv.DictReader(open("mfa/methodes.csv", encoding="utf-8"))}
      print("juste" if r == bon else "à revoir : " + ", ".join(sorted(k for k in bon.keys() | r.keys() if r.get(k) != bon.get(k))))
      PY
    expect:
      equals: "juste"
  - name: "mfa/reflexes.md répond aux trois situations, en deux phrases au moins"
    run: |-
      python3 - <<'PY'
      import re
      t = open("mfa/reflexes.md", encoding="utf-8").read()
      titres = re.findall(r"^## (.+)$", t, flags=re.M)
      print(titres == ["Une notification que je n'ai pas demandée", "Le support me demande mon code", "J'ai tapé mon code sur un faux site"], all(len(p.split()) >= 15 for p in re.split(r"^## .*$", t, flags=re.M)[1:]))
      PY
    expect:
      equals: "True True"
hints:
  - "Le nombre à recopier règle la fatigue, mais le faux site peut aussi te l'afficher."
  - "Code tapé sur un faux site : changer le mot de passe ne suffit pas, l'attaquant a peut-être une session ouverte."
---

Le programme `outils/relais.py` joue les trois rôles (Awa, le faux site et le vrai), sans rien envoyer nulle part. Il se sert de **ton** `totp.py` :

```bash
cd ~/identites-akwaba && mkdir -p mfa
./labo python outils/relais.py totp | tee mfa/relais.txt
```

Ton code est correct, et l'attaquant est entré quand même. Le défaut est dans la méthode : un code **ne sait pas où il est tapé**.

**À toi** :

1. `mfa/methodes.csv`, en-tête `methode,resiste`, avec `oui` ou `non` pour `sms`, `totp`, `notification`, `notification-nombre`, `cle-acces`, `cle-materielle` ;
2. `mfa/reflexes.md`, pour les employés de la clinique, avec ces trois titres : `## Une notification que je n'ai pas demandée`, `## Le support me demande mon code`, `## J'ai tapé mon code sur un faux site`. Dis quoi faire, et qui prévenir.
