---
title: Le test du redémarrage
points: 30
checks:
  - name: "La VM a bien redémarré APRÈS la création de pg-test"
    run: |-
      created=$(date -d "$(docker inspect -f '{{.Created}}' pg-test)" +%s)
      booted=$(date -d "$(uptime -s)" +%s)
      [ "$created" -lt "$booted" ]
  - name: "pg-test est revenu tout seul"
    run: |-
      docker inspect -f '{{.State.Running}}' pg-test
    expect:
      equals: "true"
  - name: "pg-sans-restart est resté arrêté"
    run: |-
      docker inspect -f '{{.State.Running}}' pg-sans-restart
    expect:
      equals: "false"
hints:
  - "La première vérification compare l'heure de démarrage de la VM (uptime -s) à la création de pg-test : il faut un vrai reboot, pas seulement un redémarrage de Docker."
---

Redémarre la VM :

```bash
sudo reboot
```

Après reconnexion :

```bash
systemctl is-active docker     # active : le service est revenu grâce à enable
docker ps -a                   # pg-test : Up    pg-sans-restart : Exited
```

C'est toute la leçon du chapitre : **`enable`** fait revenir le daemon, **`--restart`** fait revenir les conteneurs. Il faut les deux.

Une fois l'étape validée, fais le ménage :

```bash
docker rm -f pg-test pg-sans-restart
```
