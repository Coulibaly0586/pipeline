---
title: Réparer les jetons
points: 40
checks:
  - name: "Un jeton neuf est accepté ; modifié, expiré, vide ou absurde, il est refusé sans planter"
    run: |-
      ./labo python -c "
      import sys; sys.path.insert(0, 'erreurs'); import jetons as j
      t = j.creer('awa'); faux = t.replace('awa', 'bob', 1)
      print(j.verifier(t), *[j.verifier(x) for x in (faux, t[:-1], j.creer('awa', -5), '', 'a.b.c.d', 'é')])"
    expect:
      equals: "awa None None None None None None"
  - name: "L'ancienne clé et l'ancien calcul MD5 ne permettent plus de fabriquer un jeton"
    run: |-
      ./labo python -c "
      import hashlib, sys, time; sys.path.insert(0, 'erreurs'); import jetons as j
      c = f'admin.{int(time.time()) + 999}.00000000'
      print(j.verifier(c + '.' + hashlib.md5(('akwaba-secret-2024' + c).encode()).hexdigest()))"
    expect:
      equals: "None"
  - name: "La clé vient de cles/jetons.key : avec une autre clé, les anciens jetons ne valent plus rien"
    run: |-
      t=$(mktemp -d -p .); trap 'rm -rf "$t"' EXIT
      mkdir -p "$t/erreurs" "$t/cles"; cp erreurs/jetons.py "$t/erreurs/"; head -c 32 /dev/urandom > "$t/cles/jetons.key"
      ./labo sh -c "J=\$(python -c \"import sys; sys.path.insert(0, 'erreurs'); import jetons; print(jetons.creer('awa'))\"); cd $t && python -c \"import sys; sys.path.insert(0, 'erreurs'); import jetons; print(jetons.verifier('\$J'), jetons.verifier(jetons.creer('awa')))\""
    expect:
      equals: "None awa"
  - name: "Plus de hasard prévisible, de MD5 ni de clé dans le code ; comparaison à temps constant"
    run: |-
      echo "$(grep -cE '^(import|from) random|random\.choice|md5|akwaba-secret' erreurs/jetons.py) $(grep -c 'compare_digest' erreurs/jetons.py | awk '{print ($1 > 0)}') $(grep -cE '^(import|from) secrets|secrets\.token' erreurs/jetons.py | awk '{print ($1 > 0)}')"
    expect:
      equals: "0 1 1"
hints:
  - "L'ancienne version ne regardait jamais la date : compare int(expiration) à time.time()."
  - "Vérifie la signature AVANT de découper ou de convertir le reste : un jeton absurde est alors refusé sans erreur."
  - "compare_digest n'accepte pas les accents dans du texte : compare des octets, avec .encode() des deux côtés."
  - "Découper compte.expiration.identifiant par la droite (rsplit('.', 2)) : un nom de compte peut contenir un point."
---

Après l'audit de la clinique, on te confie le code qui gère les connexions du site :

```bash
cd ~/crypto-akwaba
cat casse/jetons.py
```

Un jeton dit « je suis awa, jusqu'à telle heure », et une signature le garantit. Le code marche, les tests passaient, et pourtant on y trouve **cinq** erreurs du tableau. Cherche-les avant de lire la suite.

**À toi** : copie-le dans `erreurs/jetons.py`, et répare-le **sans changer** ses deux fonctions publiques, `creer(compte, duree)` et `verifier(jeton)`, que le reste du site utilise. La nouvelle clé :

```bash
cd ~/crypto-akwaba
cp casse/jetons.py erreurs/jetons.py
./labo openssl rand -out cles/jetons.key 32 && chmod 600 cles/jetons.key
```

Essaie ensuite de tromper ta propre version : change le compte, retire un caractère, présente un jeton expiré, envoie n'importe quoi.

> Dans un vrai projet, prends une bibliothèque de jetons éprouvée, et lis sa documentation sur ce qu'elle vérifie **par défaut**. Plusieurs bibliothèques JWT ont longtemps accepté des jetons marqués « aucune signature ». L'exercice sert à savoir quoi leur demander.
