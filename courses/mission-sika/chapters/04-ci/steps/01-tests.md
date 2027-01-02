---
title: Les tests
points: 50
checks:
  - name: "pytest passe dans l'image d'outillage, avec au moins 5 tests"
    run: |-
      r=$(docker compose run --rm -T --no-deps outils pytest -q 2>&1 | tail -n 1); n=$(sed -n 's/^\([0-9]*\) passed.*/\1/p' <<< "$r"); [ -n "$n" ] && ! grep -qE 'failed|error' <<< "$r" && echo "$n tests verts" || echo "$r"
    expect:
      matches: '^([5-9]|[1-9][0-9]+) tests verts$'
  - name: "Les tests refusent des données cassées (SIKA_DONNEES) : une heure à 24, des étiquettes toutes à 0"
    run: |-
      awk -F, 'BEGIN { OFS = "," } NR == 1 { print; next } NR == 2 { $2 = 24 } { print }' donnees/transactions.csv > donnees/.casse-heure.csv
      awk -F, 'BEGIN { OFS = "," } NR == 1 { print; next } { $NF = 0; print }' donnees/transactions.csv > donnees/.casse-etiquettes.csv
      n=0; for f in .casse-heure .casse-etiquettes; do docker compose run --rm -T --no-deps -e SIKA_DONNEES=donnees/$f.csv outils pytest -q > /dev/null 2>&1 || n=$((n + 1)); done
      rm -f donnees/.casse-heure.csv donnees/.casse-etiquettes.csv; echo "$n/2 détectées"
    expect:
      equals: "2/2 détectées"
  - name: "Les tests et pytest.ini sont commités"
    run: |-
      echo "$(git ls-files pytest.ini | wc -l) $(git ls-files 'tests/test_*.py' | wc -l)" | awk '{print ($1 == 1 && $2 > 0) ? "commités" : "pytest.ini ou tests/ absents de Git"}'
    expect:
      equals: "commités"
hints:
  - "« ModuleNotFoundError » : pytest.ini doit dire pythonpath = entrainement, pour que les tests importent ton code."
  - "Les tests lisent le chemin des données dans la variable SIKA_DONNEES (donnees/transactions.csv par défaut) : os.environ.get(\"SIKA_DONNEES\", \"donnees/transactions.csv\")."
  - "« 1/2 détectées » : vérifie la plage de l'heure (0 à 23), et le taux de fraude (une étiquette toujours à 0 donne 0 % : invraisemblable)."
  - "--no-deps : les tests n'ont pas besoin de MLflow."
---

Écris les tests, dans `tests/`, lancés par pytest dans l'image d'outillage :

```bash
docker compose run --rm -T --no-deps outils pytest -q
```

Le minimum attendu :

- **les données** (`SIKA_DONNEES`, `donnees/transactions.csv` par défaut) : les colonnes attendues, aucune valeur manquante, aucun identifiant en double, les plages (heure de 0 à 23, montant positif, ratio positif), les catégories connues (canal, nouveau bénéficiaire), un taux de fraude vraisemblable (entre 0,2 % et 10 %) ;
- **le modèle** : entraîné par ta fonction de construction (celle de `entrainer.py`), il dépasse une PR-AUC de 0,40 sur `evaluation.csv` (le hasard fait 0,015), et il réagit dans le bon sens : une transaction au montant 5 fois plus inhabituel est plus suspecte ;
- **le coût** : la fonction de coût de `choisir_seuil.py`, sur un exemple calculé à la main (3 transactions suffisent). Une erreur de signe dans cette fonction, et le seuil part dans le mauvais sens sans que personne ne s'en aperçoive.

Un `pytest.ini` à la racine dit où sont les tests et où trouver ton code :

```ini
[pytest]
testpaths = tests
pythonpath = entrainement
addopts = -p no:cacheprovider
```

Vérifie que tes tests **échouent** quand il le faut : casse une copie des données (une heure à 24, des étiquettes toutes à 0), et lance pytest avec `-e SIKA_DONNEES=…`. Un test qui ne peut pas échouer ne protège rien.

Commite.
