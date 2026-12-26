---
title: Transformer le playbook en rôle nginx
points: 30
checks:
  - name: "Le rôle nginx a ses tâches, ses handlers et ses templates"
    run: |-
      for f in roles/nginx/tasks/main.yml roles/nginx/handlers/main.yml roles/nginx/templates/memo-nginx.conf.j2 roles/nginx/templates/index.html.j2; do test -f "$f" || exit 1; done
  - name: "site.yml applique des rôles"
    run: |-
      grep -c "^  roles:" site.yml
    expect:
      gt: 0
  - name: "Le résultat est le même : rien ne change sur les serveurs"
    run: |-
      out=$(ansible-playbook site.yml --check 2> /dev/null); t=$(grep -cE '^\S+\s+: ok=' <<< "$out"); p=$(grep -cE '^\S+\s+: ok=.*changed=0 .*failed=0' <<< "$out"); echo "$p/$t"
    expect:
      matches: "^([2-9])/\\1$"
hints:
  - "Les tâches d'un rôle sont une simple liste : pas de hosts ni de tasks: dans tasks/main.yml."
  - "Un template de rôle se cite sans chemin : src: index.html.j2 suffit."
---

Crée l'arborescence du rôle et déplaces-y les templates :

```bash
mkdir -p roles/nginx/tasks roles/nginx/handlers
mv templates roles/nginx/templates
```

`roles/nginx/tasks/main.yml` reprend les tâches de `site.yml`, sans `hosts:` ni `tasks:` : une simple liste.

```yaml
- name: Mettre à jour la liste des paquets (au plus une fois par jour)
  ansible.builtin.apt:
    update_cache: true
    cache_valid_time: 86400
  changed_when: false

- name: Installer nginx
  ansible.builtin.apt:
    name: nginx
    state: present

- name: Démarrer nginx, et au démarrage du serveur
  ansible.builtin.service:
    name: nginx
    state: started
    enabled: true

- name: Page d'accueil générée pour chaque serveur
  ansible.builtin.template:
    src: index.html.j2
    dest: /var/www/html/index.html
    owner: root
    group: root
    mode: "0644"

- name: Configurer le site Mémo
  ansible.builtin.template:
    src: memo-nginx.conf.j2
    dest: /etc/nginx/sites-available/memo
    owner: root
    group: root
    mode: "0644"
  notify: Recharger nginx

- name: Activer le site Mémo
  ansible.builtin.file:
    src: /etc/nginx/sites-available/memo
    dest: /etc/nginx/sites-enabled/memo
    state: link
  notify: Recharger nginx

- name: Désactiver le site par défaut
  ansible.builtin.file:
    path: /etc/nginx/sites-enabled/default
    state: absent
  notify: Recharger nginx
```

`roles/nginx/handlers/main.yml` :

```yaml
- name: Vérifier la configuration de nginx
  ansible.builtin.command: nginx -t
  changed_when: false
  listen: Recharger nginx

- name: Recharger nginx
  ansible.builtin.service:
    name: nginx
    state: reloaded
```

Et `site.yml` devient :

```yaml
- name: Serveurs web de Mémo
  hosts: web
  become: true
  roles:
    - nginx
```

```bash
ansible-playbook site.yml          # changed=0 : le refactoring ne change rien sur les serveurs
```
