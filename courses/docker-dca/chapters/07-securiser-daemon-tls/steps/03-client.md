---
title: Tester l'accès, avec et sans certificat
points: 30
checks:
  - name: "Avec le certificat client, le daemon répond"
    run: |-
      docker --tlsverify --tlscacert ~/docker-tls/ca.pem --tlscert ~/docker-tls/cert.pem \
        --tlskey ~/docker-tls/key.pem -H tcp://127.0.0.1:2376 version --format '{{.Server.Version}}'
    expect:
      matches: "^\\d+\\."
  - name: "Sans certificat, l'accès est refusé"
    run: |-
      docker -H tcp://127.0.0.1:2376 version
    expect:
      exit_code: 1
hints:
  - "Si l'accès avec certificat échoue avec « certificate is valid for … not 127.0.0.1 », il manque IP:127.0.0.1 dans le subjectAltName du certificat serveur."
---

Depuis la VM elle-même (grâce à `IP:127.0.0.1` dans le certificat) :

```bash
cd ~/docker-tls
docker --tlsverify --tlscacert ca.pem --tlscert cert.pem --tlskey key.pem \
  -H tcp://127.0.0.1:2376 images          # ✅ tu vois postgres:16-alpine
docker -H tcp://127.0.0.1:2376 images     # ❌ refusé sans certificat
```

Depuis un autre poste, copie `ca.pem`, `cert.pem` et `key.pem` (jamais `ca-key.pem`) dans `~/.docker/`, puis :

```bash
export DOCKER_HOST=tcp://IP_VM:2376 DOCKER_TLS_VERIFY=1
docker ps
```

Ou, plus confortable, avec un contexte :

```bash
docker context create nourri --docker "host=tcp://IP_VM:2376,ca=$HOME/.docker/ca.pem,cert=$HOME/.docker/cert.pem,key=$HOME/.docker/key.pem"
docker context use nourri
```

> Pour revenir à la config simple ensuite : retire `hosts` et `tls*` de `daemon.json`, supprime l'override (`sudo rm -r /etc/systemd/system/docker.service.d`), puis `sudo systemctl daemon-reload && sudo systemctl restart docker`. Fais-le **après** avoir validé l'étape.
