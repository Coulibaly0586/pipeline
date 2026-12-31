---
title: Réessayer une erreur passagère
points: 40
checks:
  - name: "Mémo injoignable : 3 essais, et un avertissement pour chacun des 2 premiers"
    run: |-
      .venv/bin/python memoctl.py --url http://127.0.0.1:9 etat 2>&1 | grep -cE '^WARNING .*tentative [12]/3'
    expect:
      equals: "2"
  - name: "L'attente double entre les essais (au moins 1,5 s au total, moins de 10 s)"
    run: |-
      debut=$(date +%s%N); .venv/bin/python memoctl.py --url http://127.0.0.1:9 etat > /dev/null 2>&1; duree=$(( ($(date +%s%N) - debut) / 1000000 )); [ "$duree" -ge 1500 ] && [ "$duree" -lt 10000 ] && echo "entre 1,5 et 10 s" || echo "$duree ms"
    expect:
      equals: "entre 1,5 et 10 s"
  - name: "Une erreur 404 n'est pas réessayée (la réponse ne changera pas)"
    run: |-
      .venv/bin/python memoctl.py --url http://127.0.0.1:8098/nulle-part etat 2>&1 | grep -c 'tentative'
    expect:
      equals: "0"
  - name: "Mémo en forme : aucun avertissement"
    run: |-
      .venv/bin/python memoctl.py etat 2>&1 > /dev/null | grep -c '^WARNING'
    expect:
      equals: "0"
hints:
  - "Une fonction requete(methode, url, **options) qui fait les essais : toutes les sous-commandes l'utilisent."
  - "N'attrape que requests.ConnectionError et requests.Timeout dans la boucle : une HTTPError remonte tout de suite."
  - "Attente : 0,5 s puis 1 s (0.5 * 2 ** (tentative - 1)) : 1,5 s au total pour 3 essais."
---

Ajoute les essais répétés à **toutes** les requêtes de memoctl :

- au plus **3** essais en cas d'erreur de connexion ou de délai dépassé ;
- entre deux essais, une attente qui **double** : 0,5 s, puis 1 s ;
- chaque essai raté (sauf le dernier) : `WARNING tentative N/3 échouée : …` ;
- une erreur HTTP (404, 500…) n'est **pas** réessayée.

```bash
cd ~/memo-py
time .venv/bin/python memoctl.py --url http://127.0.0.1:9 etat
.venv/bin/python memoctl.py --url http://127.0.0.1:8098/nulle-part etat
```

Arrête Mémo (`pkill -f app/memo.py`), lance `memoctl.py etat`, et relance Mémo pendant les essais : si tu es assez rapide, le deuxième ou le troisième essai réussit.
