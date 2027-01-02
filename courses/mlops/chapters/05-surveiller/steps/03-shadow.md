---
title: Observer un candidat en shadow
points: 40
checks:
  - name: "Le journal garde des prédictions en shadow : le candidat a noté des demandes, sans jamais décider"
    run: |-
      python3 -c "
      import json
      lignes = [json.loads(l) for l in open('journal/predictions.jsonl', encoding='utf-8')]
      shadow = [l for l in lignes if 'candidat' in l]
      decide = [l for l in shadow if l['candidat']['version'] == l['version']]
      print('observé' if len(shadow) >= 400 and not decide else f'{len(shadow)} lignes en shadow, {len(decide)} où le candidat décide')"
    expect:
      equals: "observé"
  - name: "/sante dit quel candidat est observé, d'après l'alias candidat du registre"
    run: |-
      alias=$(curl -s 'http://127.0.0.1:5010/api/2.0/mlflow/registered-models/alias?name=risque-credit&alias=candidat' | python3 -c "import json, sys; d = json.load(sys.stdin); print(d.get('model_version', {}).get('version', 'aucun'))"); sante=$(curl -s http://127.0.0.1:8010/sante | python3 -c "import json, sys; d = json.load(sys.stdin); print(d['candidat'] if 'candidat' in d and d['candidat'] is not None else ('aucun' if 'candidat' in d else 'clé absente'))"); [ "$alias" = "$sante" ] && echo cohérent || echo "alias : $alias, /sante : $sante"
    expect:
      equals: "cohérent"
  - name: "comparer_shadow.py donne les décisions identiques et la part de refus de chacun"
    run: |-
      docker compose run --rm -T entrainement python entrainement/comparer_shadow.py journal/predictions.jsonl 2>&1 | tail -n 2
    expect:
      matches: 'décisions identiques : [0-9.]+ %\nrefus : champion [0-9.]+ %, candidat [0-9.]+ %$'
hints:
  - "Aucune ligne en shadow : après avoir posé l'alias candidat, l'API doit recharger (POST /recharger) pour le voir."
  - "« clé absente » : /sante doit renvoyer la clé candidat, avec None quand aucun candidat n'est observé."
  - "Le candidat décide : dans predire(), la décision et la réponse viennent toujours de etat[\"modele\"], le candidat n'écrit que dans le journal."
---

La barrière du chapitre 4 juge un candidat sur un jeu mis de côté. Mais un jeu d'évaluation n'est pas la production : les vraies demandes arrivent avec leurs fautes de saisie, leurs villes nouvelles, leurs horaires. Avant de confier les décisions à un nouveau modèle, on peut le faire tourner **en shadow** : il note chaque vraie demande **en parallèle** du champion, sa réponse est journalisée, mais elle ne sort jamais de l'API. Aucun client n'est touché.

Le candidat se désigne, comme le champion, par un **alias** du registre : `candidat`. Dans `api/service.py`, ajoute cette fonction après `charger()` :

```python
def charger_candidat() -> None:
    """Le candidat (alias « candidat »), s'il existe : il note chaque demande en parallèle, sans décider."""
    etat.pop("candidat", None)
    try:
        version = mlflow.MlflowClient().get_model_version_by_alias(NOM_MODELE, "candidat").version
    except MlflowException:   # pas d'alias candidat : rien à observer
        return
    if int(version) != etat["version"]:
        etat["candidat"] = (int(version), mlflow.sklearn.load_model(f"models:/{NOM_MODELE}/{version}"))
```

Puis, à trois endroits :

- à la fin de `charger()` : `charger_candidat()` ;
- à la fin de `charger_copie()` : `etat.pop("candidat", None)` (sans registre, pas de candidat) ;
- dans `sante()`, qui dit maintenant quel candidat est observé :

```python
    candidat = etat["candidat"][0] if "candidat" in etat else None
    return {"statut": "ok", "modele": NOM_MODELE, "version": etat["version"], "source": etat["source"],
            "candidat": candidat}
```

Enfin, remplace la fin de `predire()`, à partir du commentaire du journal :

```python
    # Le journal des prédictions : ce que le modèle a vu en production, pour surveiller la dérive
    ligne = {"horodatage": datetime.now(timezone.utc).isoformat(timespec="seconds"),
             "id_pret": demande.id_pret, "entree": entree, **reponse}
    if "candidat" in etat:   # mode shadow : le candidat note la même demande, mais sa réponse ne sort pas
        version_candidat, candidat = etat["candidat"]
        ligne["candidat"] = {"version": version_candidat,
                             "probabilite_defaut": round(float(candidat.predict_proba(pd.DataFrame([entree]))[0, 1]), 4)}
    with JOURNAL.open("a", encoding="utf-8") as f:
        f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
    return reponse
```

La décision et la réponse viennent toujours du champion : le candidat n'écrit que dans le journal. Il coûte un second calcul par demande, négligeable ici.

Observe le modèle logistique en shadow (remplace `N` par son numéro de version) :

```bash
cd ~/kori
docker compose up -d --build --wait
docker compose run --rm -T entrainement python -c "
import mlflow
mlflow.MlflowClient().set_registered_model_alias('risque-credit', 'candidat', 'N')
"
curl -s -X POST http://127.0.0.1:8010/recharger; echo          # "candidat": N
python3 envoyer_lot.py donnees/lot_normal.csv
tail -n 1 journal/predictions.jsonl
```

Puis compare les deux modèles sur ces vraies demandes, avec `entrainement/comparer_shadow.py` :

```python
"""Compare, dans le journal, les décisions du champion et celles du candidat observé en shadow.

    python entrainement/comparer_shadow.py journal/predictions.jsonl
"""

import json
import sys

SEUIL_REFUS = 0.35

lignes = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
observees = [l for l in lignes if "candidat" in l]
if not observees:
    sys.exit("aucune prédiction en shadow dans le journal : l'alias candidat est-il posé, l'API rechargée ?")

# Le dernier candidat observé, et les seules demandes qu'il a notées
version = observees[-1]["candidat"]["version"]
observees = [l for l in observees if l["candidat"]["version"] == version]
refus_champion = [l["decision"] == "refus" for l in observees]
refus_candidat = [l["candidat"]["probabilite_defaut"] >= SEUIL_REFUS for l in observees]
identiques = sum(a == b for a, b in zip(refus_champion, refus_candidat))

n = len(observees)
print(f"candidat v{version} observé sur {n} demandes (champion : v{observees[-1]['version']})")
print(f"décisions identiques : {100 * identiques / n:.1f} %")
# à toi : la part de refus de chacun, au format « refus : champion 14.2 %, candidat 13.0 % »
```

```bash
docker compose run --rm -T entrainement python entrainement/comparer_shadow.py journal/predictions.jsonl
```

**À toi.** Ajoute la dernière ligne du rapport : la part de refus du champion et celle du candidat.

Un candidat qui refuserait deux fois plus de demandes, ou dont les décisions divergent souvent du champion, demande une enquête **avant** la promotion, même s'il a passé la barrière. Ici, la logistique ne fait pas mieux que le champion : on retire l'alias, et l'API arrête de l'observer.

```bash
docker compose run --rm -T entrainement python -c "
import mlflow
mlflow.MlflowClient().delete_registered_model_alias('risque-credit', 'candidat')
"
curl -s -X POST http://127.0.0.1:8010/recharger; echo          # "candidat": null
```

> L'étape d'après le shadow, c'est le **canary** : le candidat décide vraiment, mais pour une petite part des demandes (5 %, puis 25 %…), pendant qu'on surveille ses métriques. Sur Kubernetes, des outils comme Argo Rollouts automatisent cette montée progressive.
