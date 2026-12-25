---
title: Créer l'utilisateur du service et le groupe de l'équipe
points: 25
checks:
  - name: "L'utilisateur système memo existe, sans shell de connexion"
    run: |-
      getent passwd memo | cut -d: -f7
    expect:
      matches: "(nologin|false)$"
  - name: "memo est un compte système (UID inférieur à 1000)"
    run: |-
      id -u memo
    expect:
      lt: 1000
  - name: "Le groupe deploiement existe et tu en fais partie"
    run: |-
      getent group deploiement | cut -d: -f4 | tr ',' '\n' | grep -qx "$(id -un)"
hints:
  - "--system attribue un UID inférieur à 1000 et ne crée pas de dossier personnel."
  - "Tu es dans le groupe dès maintenant pour le système, mais ta session actuelle ne le voit qu'après reconnexion (ou avec newgrp deploiement)."
---

Mémo aura **son propre utilisateur**, qui ne sert qu'à lui : pas de mot de passe, pas de shell.

```bash
sudo useradd --system --home-dir /srv/memo --shell /usr/sbin/nologin memo
getent passwd memo
sudo su - memo            # « This account is currently not available. » : voulu !
```

Ceux qui déploient Mémo forment une **équipe**, représentée par un groupe :

```bash
sudo groupadd deploiement
sudo usermod -aG deploiement "$USER"      # -a : AJOUTER, sans retirer tes autres groupes
getent group deploiement
id                                         # le groupe n'apparaît qu'après reconnexion
```

> ⚠️ `usermod -G` **sans** `-a` remplace tous tes groupes secondaires : tu peux perdre `sudo` d'un coup.
