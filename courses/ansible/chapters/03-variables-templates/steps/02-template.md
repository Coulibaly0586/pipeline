---
title: Une page générée pour chaque serveur
points: 45
checks:
  - name: "web1 se présente avec son nom et son système"
    run: |-
      curl -s http://127.0.0.1:8081/
    expect:
      matches: "Servi par web1 \\(Ubuntu 24\\.04\\)"
  - name: "web2 aussi, avec sa propre couleur"
    run: |-
      curl -s http://127.0.0.1:8082/ | grep -c -e "Servi par web2" -e "#9d86d9"
    expect:
      equals: "2"
  - name: "La page vient d'un template"
    run: |-
      grep -rl --include="index.html.j2" "inventory_hostname" . | wc -l
    expect:
      gt: 0
hints:
  - "Le module template cherche ses fichiers dans templates/, à côté du playbook."
  - "ansible-playbook site.yml --diff montre la page générée pour chaque serveur."
---

Le modèle de page, `templates/index.html.j2` :

```html
<!doctype html>
<html lang="fr">
  <head>
    <meta charset="utf-8">
    <title>{{ site_nom }}</title>
  </head>
  <body style="font-family: sans-serif; border-top: 8px solid {{ couleur }}">
    <h1>{{ site_nom }}</h1>
    <p>Servi par {{ inventory_hostname }} ({{ ansible_facts['distribution'] }} {{ ansible_facts['distribution_version'] }}).</p>
  </body>
</html>
```

Dans `site.yml`, **remplace** la tâche « Page d'accueil provisoire » par :

```yaml
    - name: Page d'accueil générée pour chaque serveur
      ansible.builtin.template:
        src: index.html.j2
        dest: /var/www/html/index.html
        owner: root
        group: root
        mode: "0644"
```

```bash
mkdir -p templates
ansible-playbook site.yml --diff
curl -s http://127.0.0.1:8081/
curl -s http://127.0.0.1:8082/
```
