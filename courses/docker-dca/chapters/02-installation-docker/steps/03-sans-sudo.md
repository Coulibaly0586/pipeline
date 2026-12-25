---
title: Utiliser Docker sans sudo
points: 20
checks:
  - name: "Ton utilisateur fait partie du groupe docker"
    run: |-
      id -nG | tr ' ' '\n' | grep -qx docker
  - name: "docker ps fonctionne sans sudo"
    run: |-
      docker ps
hints:
  - "Après usermod, le nouveau groupe n'est pris en compte qu'à la prochaine connexion : déconnecte-toi, ou lance newgrp docker."
---

```bash
sudo usermod -aG docker $USER   # ajouter ton utilisateur au groupe docker
newgrp docker                   # ou se déconnecter / reconnecter
docker version                  # doit afficher Client ET Server
```

Relis l'encadré de la théorie : ce confort a un prix. Sur un serveur partagé, n'ajoute au groupe `docker` que les personnes à qui tu donnerais aussi le mot de passe root.

Si `docker ps` répond `permission denied … docker.sock`, c'est que la session n'a pas encore le groupe :

```bash
groups        # « docker » doit apparaître
```
