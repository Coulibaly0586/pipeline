---
title: Le seuil, choisi sur le coût
points: 60
checks:
  - name: "decision.yaml donne le seuil, calculé pour la version championne"
    run: |-
      c=$(curl -s 'http://127.0.0.1:5020/api/2.0/mlflow/registered-models/alias?name=detection-fraude&alias=champion' | python3 -c "import json, sys; print(json.load(sys.stdin)['model_version']['version'])" 2> /dev/null); docker compose run --rm -T --no-deps outils python -c "
      import yaml
      d = yaml.safe_load(open('decision.yaml'))
      print('seuil', 0 < float(d['seuil']) < 1, '| version', d['modele_version'], '| champion', '$c')" 2> /dev/null | awk '{print ($2 == "True" && $5 == $8) ? "seuil du champion" : $0}'
    expect:
      equals: "seuil du champion"
  - name: "Le seuil choisi coûte moins cher que 0,5, et bloque au plus 5 % des transactions"
    run: |-
      docker compose run --rm -T --no-deps outils python -c "
      import yaml
      d = yaml.safe_load(open('decision.yaml'))
      print('oui' if d['cout_fcfa'] < d['cout_seuil_0_5_fcfa'] and d['taux_blocage'] <= 0.05 else d)" 2> /dev/null
    expect:
      equals: "oui"
  - name: "Aucun autre seuil ne fait moins cher, sous la limite de 5 % (recalculé avec le champion)"
    run: |-
      docker compose run --rm -T outils python -c "
      import mlflow.sklearn, pandas as pd, yaml
      d = yaml.safe_load(open('decision.yaml'))
      m = mlflow.sklearn.load_model('models:/detection-fraude@champion')
      e = pd.read_csv(d.get('evaluation', 'donnees/evaluation.csv'))
      s = m.predict_proba(e[['heure', 'montant_fcfa', 'anciennete_compte_jours', 'transactions_24h', 'ratio_montant_habituel', 'type_transaction', 'canal', 'ville', 'nouveau_beneficiaire']])[:, 1]
      f = e['fraude'] == 1
      def cout(t): b = s >= t; return e.loc[f & ~b, 'montant_fcfa'].sum() + 5000 * (~f & b).sum()
      meilleur = min(cout(x / 100) for x in range(1, 100) if (s >= x / 100).mean() <= 0.05)
      t = float(d['seuil'])
      print('seuil optimal' if cout(t) <= meilleur and (s >= t).mean() <= 0.05 else f'seuil {t} : {cout(t)} F CFA, le meilleur coûte {meilleur}')" 2> /dev/null | tail -n 1
    expect:
      equals: "seuil optimal"
  - name: "decision.yaml et choisir_seuil.py sont commités"
    run: |-
      git ls-files decision.yaml entrainement/choisir_seuil.py | wc -l
    expect:
      equals: "2"
hints:
  - "decision.yaml doit contenir au moins : modele_version, evaluation, seuil, cout_fcfa, cout_seuil_0_5_fcfa, taux_blocage."
  - "« seuil du champion » attendu : si tu as changé de champion, relance choisir_seuil.py, le seuil d'un modèle ne vaut pas pour un autre."
  - "La limite de 5 % : ne garde que les seuils où la part des transactions dont le score dépasse le seuil est au plus 0,05, puis prends le moins cher."
---

Écris `entrainement/choisir_seuil.py`. Il charge le **champion** du registre (par son alias), note chaque transaction de `--evaluation` (`donnees/evaluation.csv` par défaut), calcule le coût des erreurs pour chaque seuil de 0,01 à 0,99, et retient le moins cher parmi ceux qui bloquent au plus `--blocage-max` des transactions (0,05 par défaut). Le coût d'un blocage à tort est `--cout-blocage` (5 000 par défaut) ; celui d'une fraude laissée passer, son montant.

Il écrit `decision.yaml`, à la racine de `~/sika`, avec ces clés :

```yaml
# Le seuil de blocage, choisi sur le coût des erreurs par entrainement/choisir_seuil.py
modele_version: 1                     # le seuil n'a de sens que pour cette version
evaluation: donnees/evaluation.csv    # les données sur lesquelles il a été calculé
seuil: 0.13
cout_blocage_fcfa: 5000
blocage_max: 0.05
cout_fcfa: 1458200                    # le coût total au seuil retenu
cout_seuil_0_5_fcfa: 1779900          # le coût au seuil « par défaut », pour comparer
rappel: 0.64                          # la part des fraudes bloquées au seuil retenu
taux_blocage: 0.015                   # la part des transactions bloquées
```

(Les valeurs ci-dessus sont un exemple : les tiennent dépendent de ton champion.)

Lance-le, regarde la différence entre le coût au seuil retenu et au seuil 0,5, puis commite `decision.yaml` avec le code. C'est ce fichier que l'API lira au jalon 3.

> Pourquoi pas le seuil qui maximise le F1, comme dans les cours ? Le F1 traite une fraude de 500 000 F CFA comme une fraude de 2 000 F CFA, et un blocage à tort comme une fraude manquée. Le coût, lui, parle la langue d'Awa : des francs CFA.
