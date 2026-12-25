---
title: Ouvrir le daemon en TCP avec vérification mutuelle
points: 25
checks:
  - name: "daemon.json active tlsverify"
    run: |-
      python3 -c "import json; print(json.load(open('/etc/docker/daemon.json')).get('tlsverify'))"
    expect:
      equals: "True"
  - name: "Le daemon écoute sur le port 2376"
    run: |-
      ss -tln | grep -c ':2376 '
    expect:
      gt: 0
hints:
  - "Si le daemon ne démarre plus : c'est presque toujours le conflit hosts / -H fd://. Vérifie l'override avec systemctl cat docker."
  - "journalctl -u docker -n 20 donne l'erreur exacte."
---

**Ajoute** ces clés à ton `/etc/docker/daemon.json` (garde les options du chapitre 04) :

```json
{
  "storage-driver": "overlay2",
  "log-driver": "json-file",
  "log-opts": { "max-size": "10m", "max-file": "3" },
  "live-restore": true,
  "hosts": ["unix:///var/run/docker.sock", "tcp://0.0.0.0:2376"],
  "tlsverify": true,
  "tlscacert": "/etc/docker/certs/ca.pem",
  "tlscert": "/etc/docker/certs/server-cert.pem",
  "tlskey": "/etc/docker/certs/server-key.pem"
}
```

Puis l'override systemd qui retire le `-H fd://` :

```bash
sudo systemctl edit docker
```

```ini
[Service]
ExecStart=
ExecStart=/usr/bin/dockerd --containerd=/run/containerd/containerd.sock
```

```bash
sudo systemctl daemon-reload && sudo systemctl restart docker
sudo ss -tlnp | grep 2376
```
