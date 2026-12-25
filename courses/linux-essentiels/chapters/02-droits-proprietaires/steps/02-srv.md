---
title: Installer Mémo dans /srv avec les bons droits
points: 35
checks:
  - name: "/srv/memo/app : root:deploiement, setgid, modifiable par l'équipe (2775)"
    run: |-
      stat -c '%U:%G %a' /srv/memo/app
    expect:
      equals: "root:deploiement 2775"
  - name: "/srv/memo/data : réservé à memo (700)"
    run: |-
      stat -c '%U:%G %a' /srv/memo/data
    expect:
      equals: "memo:memo 700"
  - name: "memo.py a hérité du groupe deploiement (effet du setgid) et n'est pas modifiable par les autres"
    run: |-
      stat -c '%G %A' /srv/memo/app/memo.py
    expect:
      matches: "^deploiement -rw.r...-.$"
  - name: "Toi-même, sans sudo, tu ne peux ni lister ni traverser les données"
    run: |-
      [ ! -r /srv/memo/data ] && [ ! -x /srv/memo/data ]
hints:
  - "install -d crée un dossier ET fixe propriétaire et droits en une commande."
  - "La dernière vérification doit échouer à lire : c'est la preuve que les droits protègent les données (pas de sudo !)."
---

Trois dossiers, trois niveaux de droits :

```bash
sudo install -d -o root -g root        -m 755  /srv/memo
sudo install -d -o root -g deploiement -m 2775 /srv/memo/app    # 2 = setgid
sudo install -d -o memo -g memo        -m 700  /srv/memo/data
ls -l /srv/memo
```

Copie le code. Grâce au **setgid**, le fichier prend le groupe `deploiement` tout seul :

```bash
sudo cp ~/serveur/app/memo.py /srv/memo/app/memo.py
sudo chmod 644 /srv/memo/app/memo.py
ls -l /srv/memo/app            # groupe : deploiement
```

Vérifie la protection des données, **sans sudo** :

```bash
ls /srv/memo/data              # Permission denied : parfait
sudo ls -la /srv/memo/data     # root, lui, peut
```

> 💡 Le code n'est **pas** modifiable par `memo` : si Mémo est compromis, l'attaquant ne peut pas réécrire le programme. Il ne peut écrire que dans `data/`.
