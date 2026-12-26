---
title: Monter deux serveurs de test
points: 30
checks:
  - name: "Les serveurs web1 et web2 tournent"
    run: |-
      docker inspect -f '{{.State.Running}}' web1 web2 | sort -u
    expect:
      equals: "true"
  - name: "systemd tourne sur les deux (de vrais serveurs Linux)"
    run: |-
      for n in web1 web2; do docker exec "$n" systemctl is-system-running --wait; done | sort -u
    expect:
      matches: "^(running|degraded)$"
  - name: "web1 accepte une connexion SSH par clé, avec l'utilisateur ansible"
    run: |-
      ssh -i lab/cle -p 2201 -o BatchMode=yes -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null ansible@127.0.0.1 whoami 2> /dev/null
    expect:
      equals: "ansible"
hints:
  - "docker logs web1 montre le démarrage de systemd."
  - "La clé publique doit être copiée AVANT docker build : elle est intégrée à l'image."
---

Les deux serveurs sont des conteneurs Ubuntu qui démarrent **systemd**, comme une vraie machine, avec un serveur SSH et un utilisateur `ansible` autorisé à utiliser `sudo`. Commence par la paire de clés SSH qu'Ansible utilisera :

```bash
cd ~/memo-ansible
mkdir -p lab
ssh-keygen -t ed25519 -f lab/cle -N "" -C "ansible@memo"
```

Le fichier `lab/Dockerfile` :

```dockerfile
# Un « serveur » de test : Ubuntu avec systemd et SSH, pour s'entraîner avec Ansible
FROM ubuntu:24.04
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      systemd systemd-sysv openssh-server python3 sudo \
 && rm -rf /var/lib/apt/lists/* \
 && systemctl enable ssh \
 && useradd --create-home --shell /bin/bash ansible \
 && echo "ansible ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/ansible  && install -d -m 700 -o ansible -g ansible /home/ansible/.ssh
# Le dossier existe déjà (700) : --chmod ne s'applique qu'au fichier
COPY --chown=ansible:ansible --chmod=600 cle.pub /home/ansible/.ssh/authorized_keys
STOPSIGNAL SIGRTMIN+3
CMD ["/sbin/init"]
```

Construis l'image et démarre les deux serveurs. `--privileged` et les `--tmpfs` permettent à systemd de tourner dans un conteneur ; chaque serveur publie son SSH (2201, 2202) et son port web (8081, 8082) :

```bash
docker build -t memo-serveur lab/
for n in 1 2; do
  docker run -d --name web$n --hostname web$n --privileged --cgroupns=private \
    --tmpfs /run --tmpfs /run/lock -p 220$n:22 -p 808$n:80 memo-serveur
done
docker ps
```

Teste la connexion SSH à `web1` :

```bash
ssh -i lab/cle -p 2201 -o StrictHostKeyChecking=no ansible@127.0.0.1 "hostname && sudo whoami"
```

> 💡 Pour tout recommencer : `docker rm -f web1 web2`, puis relance la boucle `docker run`.
