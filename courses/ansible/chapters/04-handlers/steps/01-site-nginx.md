---
title: Le site nginx de Mémo, rechargé par un handler
points: 45
checks:
  - name: "Chaque serveur signe ses réponses (en-tête X-Servi-Par)"
    run: |-
      for p in 8081 8082; do curl -sI "http://127.0.0.1:$p/" | grep -i "^x-servi-par:"; done | tr -d '\r' | tr '\n' ' '
    expect:
      matches: "(?i)x-servi-par: web1 x-servi-par: web2"
  - name: "Le site par défaut de nginx est désactivé"
    run: |-
      docker exec web1 test -e /etc/nginx/sites-enabled/default && echo présent || echo absent
    expect:
      equals: "absent"
  - name: "Le projet a un handler qui recharge nginx"
    run: |-
      grep -rl --include="*.yml" "state: reloaded" . | wc -l
    expect:
      gt: 0
hints:
  - "notify: doit reprendre exactement le nom (ou le listen) du handler."
  - "Les handlers se lancent à la fin du play : RUNNING HANDLER dans la sortie."
---

Le modèle du site, `templates/memo-nginx.conf.j2` :

```nginx
server {
    listen 80 default_server;
    server_name _;
    root /var/www/html;
    index index.html;

    # Utile pour savoir quel serveur a répondu (derrière un répartiteur de charge)
    add_header X-Servi-Par {{ inventory_hostname }} always;

    location / {
        try_files $uri $uri/ =404;
    }
}
```

Ajoute ces trois tâches **à la fin** de la liste `tasks:` de `site.yml` :

```yaml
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

Puis, au même niveau que `tasks:` (deux espaces d'indentation), la section des handlers :

```yaml
  handlers:
    - name: Vérifier la configuration de nginx
      ansible.builtin.command: nginx -t
      changed_when: false
      listen: Recharger nginx

    - name: Recharger nginx
      ansible.builtin.service:
        name: nginx
        state: reloaded
```

```bash
ansible-playbook site.yml          # trois tâches changed, puis RUNNING HANDLER
curl -sI http://127.0.0.1:8081/
```
