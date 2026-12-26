---
title: Les sauvegardes
points: 30
checks:
  - name: "Le timer memo-equipe-sauvegarde est actif et démarre au boot"
    run: |-
      echo "$(systemctl is-active memo-equipe-sauvegarde.timer) $(systemctl is-enabled memo-equipe-sauvegarde.timer)"
    expect:
      equals: "active enabled"
  - name: "Il rattrape une sauvegarde manquée (machine éteinte)"
    run: |-
      systemctl show memo-equipe-sauvegarde.timer -p Persistent
    expect:
      equals: "Persistent=yes"
  - name: "La dernière sauvegarde a réussi, lancée par systemd sous l'utilisateur equipe"
    run: |-
      systemctl show memo-equipe-sauvegarde.service -p Result -p ExecMainStatus -p User | sort | paste -sd' '
    expect:
      equals: "ExecMainStatus=0 Result=success User=equipe"
  - name: "Une archive des données de la nouvelle instance existe"
    run: |-
      f=$(find /srv/equipe/sauvegardes -name '*.tar.gz' | sort | tail -n 1); [ -n "$f" ] && tar -tzf "$f" | grep -c '^data/'
    expect:
      gt: 0
  - name: "Le script n'a pas été copié : le service réutilise /usr/local/bin/memo-sauvegarde"
    run: |-
      systemctl show memo-equipe-sauvegarde.service -p ExecStart | grep -c '/usr/local/bin/memo-sauvegarde'
    expect:
      equals: "1"
hints:
  - "Environment=MEMO_DATA_DIR=… MEMO_BACKUP_DIR=… dans l'unité .service : le script lit ces variables."
  - "Le dossier des sauvegardes doit exister et appartenir à equipe."
  - "systemctl start memo-equipe-sauvegarde.service lance une sauvegarde tout de suite, sans attendre la nuit."
---

**Ce qui est attendu :**

- un timer `memo-equipe-sauvegarde.timer`, chaque nuit, qui rattrape une sauvegarde manquée ;
- un service `memo-equipe-sauvegarde.service` qui lance **le même script** que pour Mémo (`/usr/local/bin/memo-sauvegarde`), sous l'utilisateur `equipe`, avec les dossiers de la nouvelle instance ;
- au moins une sauvegarde réussie, dans `/srv/equipe/sauvegardes`.

✔️ **Projet terminé.** Tu as installé, durci, publié et sauvegardé un service seul, sans toucher à ce qui tournait déjà : c'est le quotidien d'un administrateur Linux, et la base de tout le reste du parcours. Prochaine étape : le [cours Git](/cours/git).
