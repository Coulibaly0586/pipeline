---
title: Nommer l'attaque, et la détecter
points: 40
checks:
  - name: "analyse/attaque.csv associe chaque étape de l'intrusion à sa tactique ATT&CK"
    run: |-
      python3 - <<'PY'
      import csv
      attendu = {"cherche_des_pages": "TA0043", "essaie_des_mots_de_passe": "TA0006", "entre_avec_le_compte_admin": "TA0001", "telecharge_les_patients": "TA0010"}
      r = {x["etape"]: x["tactique"] for x in csv.DictReader(open("analyse/attaque.csv", encoding="utf-8"))}
      faux = [e for e, t in attendu.items() if r.get(e) != t]
      print("les quatre étapes" if not faux else "à revoir : " + ", ".join(faux))
      PY
    expect:
      equals: "les quatre étapes"
  - name: "detecter.sh trouve l'attaquant dans le journal de la nuit, et lui seul"
    run: |-
      bash detecter.sh journaux/acces.log | xargs
    expect:
      equals: "203.0.113.77"
  - name: "Il marche sur un autre journal : 25 échecs signalés, 20 échecs ou des pages introuvables non"
    run: |-
      t=$(mktemp); for i in $(seq 25); do echo '192.0.2.99 - - [15/Sep/2026:01:00:00 +0000] "POST /connexion HTTP/1.1" 401 27 "-" "x"'; done > "$t"; for i in $(seq 20); do echo '192.0.2.50 - - [15/Sep/2026:01:00:00 +0000] "POST /connexion HTTP/1.1" 401 27 "-" "x"'; done >> "$t"; for i in $(seq 40); do echo '192.0.2.60 - - [15/Sep/2026:01:00:00 +0000] "GET /401 HTTP/1.1" 404 27 "-" "x"'; done >> "$t"; bash detecter.sh "$t" | xargs; rm -f "$t"
    expect:
      equals: "192.0.2.99"
hints:
  - "Dans awk, $1 est l'adresse, $7 la page et $9 le code de réponse. $7 == \"/connexion\" && $9 == 401 garde les bons essais ratés."
  - "Compter par adresse : awk '… { n[$1]++ } END { for (ip in n) if (n[ip] > 20) print ip }'"
  - "Le script reçoit le journal en argument : utilise \"$1\" entre guillemets, en dehors du programme awk."
---

Reprends l'intrusion du chapitre 1, et donne un nom à chaque étape. Remplis `analyse/attaque.csv` avec les identifiants du tableau de la théorie :

```text
etape,tactique
cherche_des_pages,TA…
essaie_des_mots_de_passe,TA…
entre_avec_le_compte_admin,TA…
telecharge_les_patients,TA…
```

Ensuite, passe de l'enquête à la **détection**. Cette nuit, personne n'a rien vu. La prochaine fois, une règle doit le signaler.

**À toi** : écris `detecter.sh`, qui reçoit un journal en argument et affiche les adresses ayant **plus de 20** connexions refusées, une par ligne, et rien d'autre.

```bash
cd ~/cyber-akwaba
bash detecter.sh journaux/acces.log
```

Pourquoi 20 ? L'accueil se trompe deux ou trois fois. Trop bas, le seuil noie l'équipe sous de fausses alertes ; trop haut, il laisse passer. Et un attaquant patient essaiera une fois par heure, depuis cent adresses : **aucune règle ne suffit seule**. Régler ce compromis est le quotidien d'un analyste SOC.
