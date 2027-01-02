---
title: Corriger et vérifier
points: 35
checks:
  - name: "L'ancien mot de passe ne marche plus, et le nouveau n'est pas écrit en clair"
    run: |-
      echo "$(curl -s -o /dev/null -w '%{http_code}' -d 'compte=admin&mot_de_passe=akwaba2024' http://127.0.0.1:8040/connexion) $(python3 -c "import json, re; c = json.load(open('config/config.json', encoding='utf-8')); print('mot_de_passe' in c, bool(re.fullmatch(r'scrypt[$][0-9a-f]{32}[$][0-9a-f]{128}', c.get('mot_de_passe_hash', ''))))")"
    expect:
      matches: "^(401|429) False True$"
  - name: "Les essais sont limités : un compte inconnu est bloqué avant le onzième échec"
    run: |-
      c="verif-$RANDOM$RANDOM"; for i in $(seq 11); do curl -s -o /dev/null -w '%{http_code} ' -d "compte=$c&mot_de_passe=x" http://127.0.0.1:8040/connexion; done | awk '{print ($1 == 401 && $3 == 401 && $11 == 429) ? "bloqué" : "non bloqué, ou trop tôt : " $0}'
    expect:
      equals: "bloqué"
  - name: "La page de debug n'existe plus"
    run: |-
      curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8040/debug
    expect:
      equals: "404"
  - name: "Les trois en-têtes de protection sont envoyés"
    run: |-
      curl -s -i http://127.0.0.1:8040/ | grep -ciE '^(x-content-type-options|x-frame-options|content-security-policy):'
    expect:
      equals: "3"
  - name: "Le service rendu aux patients est intact, et l'export toujours protégé"
    run: |-
      echo "$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8040/) $(curl -s http://127.0.0.1:8040/rendezvous | python3 -c "import json, sys; print(json.load(sys.stdin)['rendezvous'])") $(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8040/export/patients.csv)"
    expect:
      matches: "^200 36 (401|429)$"
hints:
  - "mot_de_passe_hash remplace mot_de_passe : supprime l'ancienne ligne, et vérifie les virgules avec python3 -m json.tool config/config.json."
  - "essais_max : 5 est un bon départ. 1 ou 2 bloqueraient l'accueil à la première faute de frappe."
  - "429 : tu as toi-même déclenché le blocage. Il dure une minute."
---

Le site relit `config/config.json` à chaque demande : chaque correction s'essaie aussitôt. Garde une copie de l'original, **hors** du dossier de configuration, le temps de finir.

Le nouveau mot de passe ne doit pas être écrit en clair, même dans un fichier de configuration. On stocke son empreinte, avec une fonction **volontairement lente** (ici `scrypt`), pour ralentir celui qui volerait le fichier :

```bash
cd ~/cyber-akwaba
python3 outils/hacher.py
```

La valeur affichée va dans un réglage `mot_de_passe_hash`, qui **remplace** `mot_de_passe`.

**À toi** : corrige les quatre problèmes. Après chacun, rejoue la preuve de ton audit : elle doit échouer. Et vérifie que ton nouveau mot de passe ouvre bien la porte à celui qui le connaît (`-u admin` sans mot de passe : curl le demande, et il ne reste pas dans l'historique du terminal) :

```bash
curl -s -u admin http://127.0.0.1:8040/export/patients.csv | wc -l        # 1201 lignes
```

> Le blocage porte sur le **compte** : un plaisantin peut donc empêcher l'accueil de se connecter en échouant exprès. Chaque protection a un coût, et une façon d'être détournée. Un second facteur d'authentification réglerait mieux le problème ; c'est au programme du cours sur les identités.
