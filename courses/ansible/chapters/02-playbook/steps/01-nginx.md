---
title: Installer nginx sur les deux serveurs
points: 40
checks:
  - name: "Le playbook site.yml est syntaxiquement valide"
    run: |-
      ansible-playbook site.yml --syntax-check
  - name: "nginx répond sur web1 et web2"
    run: |-
      for p in 8081 8082; do curl -sI "http://127.0.0.1:$p/" | grep -ci "^server: nginx"; done | sort -u
    expect:
      equals: "1"
  - name: "nginx est activé au démarrage sur les deux serveurs"
    run: |-
      for n in web1 web2; do docker exec "$n" systemctl is-enabled nginx; done | sort -u
    expect:
      equals: "enabled"
hints:
  - "hosts: web vise le groupe de l'inventaire ; become: true utilise sudo."
  - "update_cache: true équivaut à apt update ; cache_valid_time évite de le refaire à chaque lancement."
---

Ton premier playbook, `site.yml` :

```yaml
- name: Serveurs web de Mémo
  hosts: web
  become: true
  tasks:
    - name: Mettre à jour la liste des paquets (au plus une fois par jour)
      ansible.builtin.apt:
        update_cache: true
        cache_valid_time: 86400
      changed_when: false   # de simples métadonnées : ne compte pas comme un changement

    - name: Installer nginx
      ansible.builtin.apt:
        name: nginx
        state: present

    - name: Démarrer nginx, et au démarrage du serveur
      ansible.builtin.service:
        name: nginx
        state: started
        enabled: true
```

```bash
cd ~/memo-ansible
ansible-playbook site.yml --syntax-check
ansible-playbook site.yml
curl -s http://127.0.0.1:8081/ | head -n 5
curl -s http://127.0.0.1:8082/ | head -n 5
```

Lis le récapitulatif : les deux tâches sont `changed` sur chaque serveur.
