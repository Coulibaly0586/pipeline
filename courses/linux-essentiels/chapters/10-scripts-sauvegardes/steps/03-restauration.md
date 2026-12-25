---
title: Tester la restauration
points: 20
checks:
  - name: "La note restaurée est identique à l'originale"
    run: |-
      grep -c "Premier service systemd" rapports/restauration/data/notes.json
    expect:
      gt: 0
  - name: "rapports/restauration.txt liste le contenu de l'archive"
    run: |-
      grep -c "data/notes.json" rapports/restauration.txt
    expect:
      gt: 0
hints:
  - "On restaure dans un dossier à part, jamais par-dessus les données en service."
---

Une sauvegarde ne vaut que si on sait la restaurer. On le fait **à côté**, sans toucher aux données en service :

```bash
cd ~/serveur
derniere=$(ls -1t /srv/memo/sauvegardes/memo-*.tar.gz | head -1)
echo "archive : $derniere"
sudo tar -tzf "$derniere" | tee rapports/restauration.txt
mkdir -p rapports/restauration
sudo tar -xzf "$derniere" -C rapports/restauration
sudo chown -R "$(id -un)": rapports/restauration
cat rapports/restauration/data/notes.json
```

✔️ **Fin du cours Linux.** Ton serveur a un utilisateur de service, des droits stricts, un service systemd durci et supervisé, nginx en façade, SSH par clé, un pare-feu, des mises à jour de sécurité automatiques et des sauvegardes testées. Prochaine étape : conteneuriser une application entière avec le [cours Docker](/cours/docker-dca).
