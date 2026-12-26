---
title: L'inventaire et les commandes ad hoc
points: 30
checks:
  - name: "L'inventaire range web1 et web2 dans le groupe web"
    run: |-
      ansible-inventory --graph web
    expect:
      matches: "(?s)@web:.*web1.*web2"
  - name: "Ansible joint les deux serveurs (ping)"
    run: |-
      ansible all -m ping -o 2> /dev/null | grep -c "SUCCESS"
    expect:
      equals: "2"
  - name: "Il peut devenir root (sudo) sur les deux"
    run: |-
      ansible all -b -m command -a "whoami" -o 2> /dev/null | grep -c "root"
    expect:
      equals: "2"
hints:
  - "ansible-inventory --graph montre les groupes vus par Ansible."
  - "ansible.cfg doit être dans le dossier où tu lances ansible."
---

L'**inventaire** `inventaire.ini` : les serveurs, leurs groupes et comment les joindre.

```ini
[web]
web1 ansible_port=2201
web2 ansible_port=2202

[web:vars]
ansible_host=127.0.0.1
```

`web1` et `web2` sont des noms d'inventaire ; Ansible se connecte à `ansible_host` sur `ansible_port`.

Le fichier `ansible.cfg`, lu automatiquement dans le dossier courant, évite de tout répéter :

```ini
[defaults]
inventory = inventaire.ini
remote_user = ansible
private_key_file = lab/cle
interpreter_python = auto_silent
# Serveurs de test sur ta machine uniquement : JAMAIS en production
host_key_checking = False

[ssh_connection]
pipelining = True
```

Vérifie, puis lance tes premières commandes ad hoc :

```bash
ansible-inventory --graph
ansible all -m ping
ansible web -m command -a "uptime"
ansible web1 -m setup -a "filter=ansible_distribution*"   # les « faits » collectés
ansible all -b -m command -a "whoami"                      # -b : become, via sudo
```
