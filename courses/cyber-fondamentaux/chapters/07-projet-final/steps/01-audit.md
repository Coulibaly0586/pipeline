---
title: Trouver et prouver
points: 35
checks:
  - name: "L'autorisation couvre le site du labo"
    run: |-
      d=$(sed -n 's/^debut: *//p' cadre/autorisation.txt | cut -c1-10); python3 outils/perimetre.py cadre/autorisation.txt 127.0.0.1:8040 "$d"
    expect:
      equals: "OUI"
  - name: "audit/constats.csv contient les quatre problèmes restants"
    run: |-
      python3 - <<'PY'
      import csv
      import re
      r = [x["probleme"].lower() for x in csv.DictReader(open("audit/constats.csv", encoding="utf-8"))]
      motifs = [r"mot de passe.*(faible|devin|simple|clair|évident)", r"(essai|tentative|connexion).*(illimit|limite|blocage|nombre)|(illimit|limite|blocage).*(essai|tentative|connexion)", r"debug|débogage|diagnostic", r"en-?t[êe]te"]
      print(sum(any(re.search(m, p) for p in r) for m in motifs), "sur 4")
      PY
    expect:
      equals: "4 sur 4"
  - name: "Chaque constat a une preuve rejouable, une gravité et une correction"
    run: |-
      python3 - <<'PY'
      import csv
      r = list(csv.DictReader(open("audit/constats.csv", encoding="utf-8")))
      print(len(r) >= 4 and all(("curl" in x["preuve"] or "config" in x["preuve"]) and x["gravite"] in ("faible", "moyenne", "elevee", "critique") and len(x["correction"]) >= 15 for x in r))
      PY
    expect:
      equals: "True"
  - name: "Le mot de passe n'est recopié nulle part dans l'audit"
    run: |-
      grep -rl 'akwaba2024' audit | wc -l | xargs
    expect:
      equals: "0"
hints:
  - "Commence par lire config/config.json : chaque réglage est une question. Ensuite, prouve l'effet avec curl."
  - "Combien de mots de passe faux peut-on envoyer de suite ? Essaie dix fois avec une boucle for."
  - "curl -i affiche les en-têtes. Un site qui reçoit du public devrait en envoyer de protection : X-Content-Type-Options, X-Frame-Options, Content-Security-Policy."
  - "Les titres doivent nommer le problème : « mot de passe faible », « essais de connexion illimités », « page de debug accessible », « en-têtes de sécurité absents »."
---

**À toi** : trouve les quatre faiblesses qui restent, **sans rien corriger pour l'instant**. Une fois la faille fermée, tu ne pourrais plus la prouver.

```bash
cd ~/cyber-akwaba && mkdir -p audit
python3 outils/perimetre.py cadre/autorisation.txt 127.0.0.1:8040       # OUI, sinon on s'arrête là
curl -i http://127.0.0.1:8040/
```

Note-les dans `audit/constats.csv`, avec une gravité parmi `faible`, `moyenne`, `elevee`, `critique` :

```text
probleme,preuve,gravite,correction
"…","curl …","…","…"
```

La colonne `preuve` contient une commande que quelqu'un d'autre peut relancer, ou le réglage en cause dans `config/config.json`. Dans un CSV, un guillemet à l'intérieur d'un texte entre guillemets se double (`""`) ; le plus simple est d'utiliser des apostrophes dans tes commandes.

Masque les secrets : écris `akw****`, jamais le mot de passe entier.
