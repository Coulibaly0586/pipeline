---
title: Écrire la configuration de base du serveur Nourri
points: 35
checks:
  - name: "/etc/docker/daemon.json est un JSON valide"
    run: |-
      python3 -m json.tool /etc/docker/daemon.json > /dev/null
  - name: "Le daemon utilise le logging driver json-file"
    run: |-
      docker info --format '{{.LoggingDriver}}'
    expect:
      equals: "json-file"
  - name: "La rotation des logs est configurée (max-size)"
    run: |-
      python3 -c "import json; print(json.load(open('/etc/docker/daemon.json')).get('log-opts', {}).get('max-size', ''))"
    expect:
      equals: "10m"
  - name: "live-restore est actif"
    run: |-
      docker info --format '{{.LiveRestoreEnabled}}'
    expect:
      equals: "true"
hints:
  - "Le fichier n'existe pas au départ : crée-le avec sudo nano /etc/docker/daemon.json (ou vim)."
  - "storage-driver et log-driver exigent un restart, pas un reload."
---

Crée `/etc/docker/daemon.json` :

```json
{
  "storage-driver": "overlay2",
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  },
  "live-restore": true
}
```

Valide, puis applique :

```bash
sudo dockerd --validate --config-file=/etc/docker/daemon.json   # configuration OK
sudo systemctl restart docker
docker info | grep -E "Storage Driver|Logging Driver|Live Restore"
```

> Si `systemctl restart docker` échoue, la réponse est presque toujours dans les logs du daemon : `journalctl -u docker -n 20`.
