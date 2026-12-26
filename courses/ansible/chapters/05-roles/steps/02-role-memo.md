---
title: Le rôle memo, publié derrière nginx
points: 50
checks:
  - name: "L'API Mémo répond derrière nginx, sur les deux serveurs"
    run: |-
      for p in 8081 8082; do curl -s "http://127.0.0.1:$p/sante"; echo; done | grep -c '"statut": "ok"'
    expect:
      equals: "2"
  - name: "Mémo tourne comme service systemd, activé au démarrage"
    run: |-
      for n in web1 web2; do docker exec "$n" systemctl is-enabled memo; docker exec "$n" systemctl is-active memo; done | sort -u | tr '\n' ' '
    expect:
      equals: "active enabled"
  - name: "Avec un utilisateur dédié, pas root"
    run: |-
      docker exec web1 ps -o user= -C python3
    expect:
      equals: "memo"
  - name: "Le playbook complet reste idempotent"
    run: |-
      out=$(ansible-playbook site.yml --check 2> /dev/null); t=$(grep -cE '^\S+\s+: ok=' <<< "$out"); p=$(grep -cE '^\S+\s+: ok=.*changed=0 .*failed=0' <<< "$out"); echo "$p/$t"
    expect:
      matches: "^([2-9])/\\1$"
hints:
  - "systemctl status memo et journalctl -u memo, dans le serveur : docker exec -it web1 bash"
  - "daemon_reload: true fait relire les unités systemd après la copie de memo.service."
---

Récupère l'API Mémo du cours Linux dans le rôle :

```bash
mkdir -p roles/memo/tasks roles/memo/handlers roles/memo/templates roles/memo/files roles/memo/defaults
curl -fsSL https://raw.githubusercontent.com/Coulibaly0586/pipeline/main/projets/linux-serveur/memo.py -o roles/memo/files/memo.py
```

Les valeurs par défaut du rôle, `roles/memo/defaults/main.yml` (le `memo_port` de `group_vars/web.yml` les surcharge) :

```yaml
memo_port: 8080
memo_dossier: /srv/memo
```

Le service, `roles/memo/templates/memo.service.j2`, le même qu'au cours Linux, avec des variables :

```ini
[Unit]
Description=Mémo, l'API de notes
After=network.target

[Service]
User=memo
Group=memo
WorkingDirectory={{ memo_dossier }}/app
Environment=MEMO_PORT={{ memo_port }} MEMO_DATA_DIR={{ memo_dossier }}/data
ExecStart=/usr/bin/python3 {{ memo_dossier }}/app/memo.py
Restart=on-failure
RestartSec=2

# Durcissement : un bac à sable sans conteneur
NoNewPrivileges=yes
ProtectSystem=strict
ReadWritePaths={{ memo_dossier }}/data
ProtectHome=yes
PrivateTmp=yes

[Install]
WantedBy=multi-user.target
```

Les tâches, `roles/memo/tasks/main.yml` :

```yaml
- name: Créer l'utilisateur système memo
  ansible.builtin.user:
    name: memo
    system: true
    shell: /usr/sbin/nologin
    home: "{{ memo_dossier }}"
    create_home: false

- name: Créer les dossiers de Mémo
  ansible.builtin.file:
    path: "{{ item.path }}"
    state: directory
    owner: "{{ item.owner }}"
    group: memo
    mode: "{{ item.mode }}"
  loop:
    - { path: "{{ memo_dossier }}", owner: root, mode: "0755" }
    - { path: "{{ memo_dossier }}/app", owner: root, mode: "0755" }
    - { path: "{{ memo_dossier }}/data", owner: memo, mode: "0750" }

- name: Installer l'application
  ansible.builtin.copy:
    src: memo.py
    dest: "{{ memo_dossier }}/app/memo.py"
    owner: root
    group: root
    mode: "0644"
  notify: Redémarrer Mémo

- name: Installer le service systemd
  ansible.builtin.template:
    src: memo.service.j2
    dest: /etc/systemd/system/memo.service
    owner: root
    group: root
    mode: "0644"
  notify: Redémarrer Mémo

- name: Démarrer Mémo, et au démarrage du serveur
  ansible.builtin.systemd_service:
    name: memo
    state: started
    enabled: true
    daemon_reload: true
```

Le handler, `roles/memo/handlers/main.yml` :

```yaml
- name: Redémarrer Mémo
  ansible.builtin.systemd_service:
    name: memo
    state: restarted
    daemon_reload: true
```

nginx doit maintenant transmettre l'API à Mémo. Dans `roles/nginx/templates/memo-nginx.conf.j2`, ajoute ce bloc juste avant le `location /` :

```nginx
    location ~ ^/(sante|notes)$ {
        proxy_pass http://127.0.0.1:{{ memo_port }};
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
```

Enfin, ajoute le rôle dans `site.yml`, **avant** nginx :

```yaml
  roles:
    - memo
    - nginx
```

```bash
ansible-playbook site.yml
curl -s http://127.0.0.1:8081/sante
curl -s -X POST -d '{"texte": "Déployé par Ansible"}' http://127.0.0.1:8082/notes
curl -s http://127.0.0.1:8082/notes
ansible-playbook site.yml          # changed=0
```
