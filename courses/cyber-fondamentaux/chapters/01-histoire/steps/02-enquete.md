---
title: Que s'est-il passé cette nuit ?
points: 50
checks:
  - name: "enquete/faits.txt donne l'adresse de l'attaquant"
    run: |-
      python3 - <<'PY'
      import collections, re
      faits = {k.strip(): v.strip() for k, _, v in (l.partition(":") for l in open("enquete/faits.txt", encoding="utf-8"))}
      echecs = collections.Counter(l.split()[0] for l in open("journaux/acces.log") if "/connexion" in l and " 401 " in l)
      print("juste" if faits.get("adresse") == echecs.most_common(1)[0][0] else "ce n'est pas cette adresse")
      PY
    expect:
      equals: "juste"
  - name: "Le nombre de mots de passe refusés à cette adresse"
    run: |-
      python3 - <<'PY'
      import collections
      faits = {k.strip(): v.strip() for k, _, v in (l.partition(":") for l in open("enquete/faits.txt", encoding="utf-8"))}
      echecs = collections.Counter(l.split()[0] for l in open("journaux/acces.log") if "/connexion" in l and " 401 " in l)
      print("juste" if faits.get("mots_de_passe_refuses") == str(echecs.most_common(1)[0][1]) else "recompte : les réponses 401 de cette adresse à /connexion")
      PY
    expect:
      equals: "juste"
  - name: "L'heure à laquelle elle a réussi à entrer, et le fichier emporté"
    run: |-
      python3 - <<'PY'
      import collections
      faits = {k.strip(): v.strip() for k, _, v in (l.partition(":") for l in open("enquete/faits.txt", encoding="utf-8"))}
      lignes = open("journaux/acces.log").read().splitlines()
      ip = collections.Counter(l.split()[0] for l in lignes if "/connexion" in l and " 401 " in l).most_common(1)[0][0]
      siennes = [l.split() for l in lignes if l.startswith(ip + " ")]
      entree = next(l[3].split(":", 1)[1] for l in siennes if l[6] == "/connexion" and l[8] == "200")
      vol = [l[6] for l in siennes if l[8] == "200"][-1]
      print("heure juste" if faits.get("heure_entree") == entree else "heure à revoir", "| fichier juste" if faits.get("fichier_emporte") == vol else "| fichier à revoir")
      PY
    expect:
      equals: "heure juste | fichier juste"
hints:
  - "Commence par qui échoue le plus : grep ' 401 ' journaux/acces.log | awk '{print $1}' | sort | uniq -c | sort -rn | head"
  - "Ensuite, suis cette seule adresse : grep '^ADRESSE ' journaux/acces.log | less. La fin est la plus intéressante."
  - "Deux échecs suivis d'une réussite, le matin, depuis une adresse habituelle : quelqu'un de l'accueil s'est trompé. Ce n'est pas une attaque."
---

Lundi matin, l'accueil signale que le site « était bizarre cette nuit ». Tu as le journal de la nuit, `journaux/acces.log` : plus de mille lignes, presque toutes normales.

```bash
cd ~/cyber-akwaba
wc -l journaux/acces.log
head -n 3 journaux/acces.log
awk '{print $9}' journaux/acces.log | sort | uniq -c        # combien de réponses de chaque sorte
```

**À toi** : trouve ce qui s'est passé, et note les faits dans `enquete/faits.txt`, sous cette forme exacte :

```text
adresse: 
mots_de_passe_refuses: 
heure_entree: HH:MM:SS
fichier_emporte: /…
```

Trois outils suffisent : `grep` garde les lignes qui contiennent un texte, `awk '{print $1}'` affiche une colonne, `sort | uniq -c | sort -rn` compte et classe.

Quand tu as trouvé, relis toutes les lignes de l'attaquant dans l'ordre : il **regarde** d'abord ce qui existe, il **essaie** des mots de passe toutes les quelques secondes, il **entre**, puis il **emporte**. Moins d'une demi-heure en tout. Au chapitre 3, tu donneras un nom à chacune de ces étapes.

> Note des faits, pas des suppositions. « L'adresse 203… a reçu 200 sur /connexion à telle heure » est un fait. « Un pirate russe » n'en est pas un : une adresse ne dit pas qui est derrière, elle peut appartenir à une machine piratée.
