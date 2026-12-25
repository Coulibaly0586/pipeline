---
title: Créer l'arborescence du projet
points: 25
checks:
  - name: "Les six dossiers du projet existent dans ~/serveur"
    run: |-
      for d in app config scripts rapports logs sauvegardes; do test -d "$d" || exit 1; done
  - name: "Le dossier de travail est bien dans ton dossier personnel"
    run: |-
      [ "$(pwd)" = "$HOME/serveur" ]
hints:
  - "mkdir -p crée aussi les dossiers parents, et ne se plaint pas s'ils existent déjà."
  - "Les accolades {app,config} sont développées par bash : mkdir -p ~/serveur/{app,config} crée les deux."
---

Une machine Ubuntu ou Debian suffit : la VM du [lab Pipeline](/cours/docker-dca/01-projet-nourri) convient parfaitement.

```bash
cd ~                                   # ton dossier personnel
pwd                                    # /home/<toi>
mkdir -p ~/serveur/{app,config,scripts,rapports,logs,sauvegardes}
cd ~/serveur
ls -l
tree ~/serveur                         # sudo apt install -y tree si besoin
```
