---
title: Un seul script, de l'export aux résultats
points: 60
checks:
  - name: "modele_kori.py part de l'export brut, et le nettoie : 4 000 prêts"
    run: |-
      grep -c 'prets_bruts.csv' modele_kori.py > /dev/null && rm -f resultats.json && ./py modele_kori.py > /dev/null && ./py -c "import json; print(json.load(open('resultats.json'))['nb_prets'])"
    expect:
      equals: "4000"
  - name: "Ni la fuite (relance_envoyee), ni le sexe, ni la cible parmi les variables d'entrée"
    run: |-
      ./py -c "import json; v = json.load(open('resultats.json'))['variables']; print(len(v) >= 5, sorted(set(v) & {'sexe', 'relance_envoyee', 'defaut', 'id_pret'}))"
    expect:
      equals: "True []"
  - name: "Une AUC de test plausible (entre 0,78 et 0,84), et une AUC de validation croisée à côté"
    run: |-
      ./py -c "import json; r = json.load(open('resultats.json')); print(0.78 <= r['auc_test'] <= 0.84, 0.5 < r['auc_validation_croisee'] < 1)"
    expect:
      equals: "True True"
  - name: "Le seuil de moindre coût, 0,30, coûte moins cher que 0,5"
    run: |-
      ./py -c "import json; r = json.load(open('resultats.json')); c = r['cout_test_fcfa']; print(r['seuil'], c['seuil_retenu'] < c['seuil_0_5'])"
    expect:
      equals: "0.3 True"
  - name: "Le taux d'accord par sexe est mesuré, et le ratio en découle"
    run: |-
      ./py -c "import json; r = json.load(open('resultats.json')); t = r['taux_accord_par_sexe']; print(sorted(t), abs(r['ratio_accord_sexe'] - min(t.values()) / max(t.values())) < 0.01)"
    expect:
      equals: "['F', 'M'] True"
  - name: "Reproductible : deux lancements donnent exactement le même resultats.json"
    run: |-
      a=$(md5sum < resultats.json); ./py modele_kori.py > /dev/null; b=$(md5sum < resultats.json); [ "$a" = "$b" ] && echo identique
    expect:
      equals: "identique"
hints:
  - "nb_prets à 4025 : le script doit supprimer les doublons, comme nettoyer.py."
  - "AUC au-dessus de 0,9 : relance_envoyee est parmi les variables, c'est la fuite du chapitre 3."
  - "Deux résultats différents : une graine manque quelque part (train_test_split, l'arbre, la validation croisée)."
---

Écris `modele_kori.py`, d'après le cahier des charges de la théorie. Il remplace tous les scripts des chapitres précédents : il ne lit que `donnees/prets_bruts.csv`, et n'écrit que `resultats.json`.

```bash
cd ~/ml-bases
./py modele_kori.py
cat resultats.json
```

Relis les chiffres avant de passer à la suite : ils doivent être ceux des chapitres 4 à 6. Un chiffre qui a changé, c'est une étape qui a changé.
