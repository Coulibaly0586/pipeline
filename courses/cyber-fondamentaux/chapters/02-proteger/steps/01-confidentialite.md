---
title: Fermer la porte ouverte
points: 25
checks:
  - name: "Sans identifiants, le fichier des patients est refusé (401)"
    run: |-
      curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8040/export/patients.csv
    expect:
      equals: "401"
  - name: "L'export n'est plus public dans config/config.json"
    run: |-
      python3 -c "import json; print(json.load(open('config/config.json', encoding='utf-8'))['export_public'])"
    expect:
      equals: "False"
  - name: "Le reste du site fonctionne toujours"
    run: |-
      curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8040/
    expect:
      equals: "200"
hints:
  - "Dans un fichier JSON, vrai et faux s'écrivent true et false, sans guillemets."
  - "Plus rien ne répond : config.json est mal formé. python3 -m json.tool config/config.json montre la ligne fautive."
---

L'attaquant a trouvé un mot de passe, puis téléchargé la liste des patients. Mais en avait-il seulement besoin ?

```bash
cd ~/cyber-akwaba
curl -s http://127.0.0.1:8040/export/patients.csv | head -n 3
```

Aucun identifiant demandé. N'importe qui, en connaissant l'adresse, obtient les prénoms, téléphones et motifs de consultation de 1 200 patients. C'est l'une des causes de fuite les plus banales : pas un exploit, un **réglage**.

**À toi** : trouve dans `config/config.json` le réglage en cause, et corrige-le. Le site relit ce fichier à chaque demande.

Une correction se vérifie des **deux** côtés : ce qui devait être interdit l'est, et ce qui devait marcher marche encore.

```bash
cd ~/cyber-akwaba
curl -i -s http://127.0.0.1:8040/export/patients.csv | head -n 1              # refusé
curl -s -u admin:akwaba2024 http://127.0.0.1:8040/export/patients.csv | wc -l # accepté avec un compte
```

Le mot de passe de ce compte est mauvais, et l'attaquant le connaît : tu t'en occuperas au projet final.
