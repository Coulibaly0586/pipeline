---
title: Les règles dans l'API
points: 35
checks:
  - name: "Awa lit le dossier de son patient, pas celui d'un confrère"
    run: |-
      for d in D-101 D-103; do ./enligne python outils/appeler.py awa GET /dossiers/$d | cut -c1-3; done | xargs
    expect:
      equals: "200 403"
  - name: "Sans jeton : 401. Koffi, sur un dossier médical : 403, mais les rendez-vous lui sont ouverts"
    run: |-
      { ./enligne python outils/appeler.py personne GET /dossiers/D-101; ./enligne python outils/appeler.py koffi GET /dossiers/D-101; ./enligne python outils/appeler.py koffi GET /dossiers/D-101/rendezvous; } | cut -c1-3 | xargs
    expect:
      equals: "401 403 200"
  - name: "L'export est ouvert au médecin du patient, et à personne d'autre"
    run: |-
      { ./enligne python outils/appeler.py awa GET /dossiers/D-101/export; ./enligne python outils/appeler.py awa GET /dossiers/D-103/export; ./enligne python outils/appeler.py mariam GET /dossiers/D-101/export; } | cut -c1-3 | xargs
    expect:
      equals: "200 403 403"
  - name: "… et il exige deux preuves"
    run: |-
      ./labo python - <<'PY'
      from droits import autorise
      d = {"id": "D-1", "medecin": "awa", "prescripteur": "awa"}
      print([bool(autorise({"compte": "awa", "roles": ["medecin"], "amr": p}, "exporter-dossier", d)) for p in (["pwd"], ["pwd", "otp"])])
      PY
    expect:
      equals: "[False, True]"
hints:
  - "« connexion impossible » : docker compose up -d api. Regarde aussi docker logs identites-api."
  - "Une condition peut en réunir deux : def … (qui, dossier): return son_patient(qui, dossier) and double_preuve(qui, dossier)"
  - "Ton droits.py est relu à chaque requête : pas besoin de redémarrer l'API."
---

L'API appelle ton `jeton.py`, puis ton `droits.py` :

```bash
cd ~/identites-akwaba
docker compose up -d api
./enligne python outils/appeler.py awa GET /dossiers/D-101
./enligne python outils/appeler.py awa GET /dossiers/D-103
./enligne python outils/appeler.py koffi GET /dossiers/D-101/rendezvous
```

Awa a changé un seul chiffre dans l'adresse : c'est l'attaque IDOR, et ta condition `son_patient` l'arrête.

Un collègue vient d'ajouter une route d'export, **sans écrire de règle** :

```bash
cd ~/identites-akwaba
./enligne python outils/appeler.py awa GET /dossiers/D-101/export
docker logs identites-api 2>&1 | tail -n 4
```

403 : l'oubli bloque, il ne fuit pas. Et le journal garde qui a demandé quoi, et la décision.

**À toi** : ouvre l'action `exporter-dossier` au médecin du patient, **seulement** s'il est connecté avec deux preuves.
