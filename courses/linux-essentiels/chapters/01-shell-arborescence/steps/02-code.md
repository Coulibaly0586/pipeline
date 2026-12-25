---
title: Récupérer le code de Mémo
points: 25
checks:
  - name: "app/memo.py est présent et c'est du Python valide"
    run: |-
      python3 -m py_compile app/memo.py
  - name: "Mémo répond à un premier essai"
    run: |-
      cat rapports/premier-essai.json
    expect:
      contains: '"statut": "ok"'
hints:
  - "curl -fsSL : -f échoue sur une erreur HTTP, -sS reste silencieux sauf erreur, -L suit les redirections."
  - "Si le port 8080 est déjà pris, un autre programme l'utilise : ss -ltnp | grep 8080"
---

Mémo est un seul fichier Python, sans dépendance :

```bash
cd ~/serveur
curl -fsSL https://raw.githubusercontent.com/Coulibaly0586/pipeline/main/projets/linux-serveur/memo.py -o app/memo.py
less app/memo.py          # q pour quitter, / pour chercher
```

Un premier essai, à la main. Le `&` lance Mémo **en arrière-plan** (chapitre 4), puis on l'interroge :

```bash
python3 app/memo.py &
sleep 1
curl -s http://127.0.0.1:8080/sante | tee rapports/premier-essai.json
kill %1                   # arrête la tâche n°1 lancée depuis ce shell
```

`tee` affiche **et** enregistre la sortie dans un fichier.
