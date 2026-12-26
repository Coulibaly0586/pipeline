---
title: Déposer le secret sur les serveurs, sans fuite
points: 40
checks:
  - name: "Le fichier d'environnement de Mémo est réservé à root (600)"
    run: |-
      for n in web1 web2; do docker exec "$n" stat -c "%a %U" /etc/memo/memo.env; done | sort -u
    expect:
      equals: "600 root"
  - name: "Il contient le jeton déchiffré (48 caractères hexadécimaux)"
    run: |-
      docker exec web1 cat /etc/memo/memo.env
    expect:
      matches: "^MEMO_JETON=[0-9a-f]{48}$"
  - name: "Le service Mémo le charge"
    run: |-
      docker exec web1 systemctl show memo -p EnvironmentFiles
    expect:
      contains: "/etc/memo/memo.env"
  - name: "La tâche qui écrit le secret masque sa sortie (no_log)"
    run: |-
      grep -c "no_log: true" roles/memo/tasks/main.yml
    expect:
      gt: 0
hints:
  - "EnvironmentFile est lu par systemd (root) : le fichier peut rester en 600 root."
  - "Après la modification de memo.service, le handler redémarre Mémo."
---

Le modèle du fichier, `roles/memo/templates/memo.env.j2` :

```ini
MEMO_JETON={{ memo_jeton }}
```

Dans `roles/memo/tasks/main.yml`, ajoute ces deux tâches **avant** « Installer le service systemd » :

```yaml
- name: Créer le dossier de configuration de Mémo
  ansible.builtin.file:
    path: /etc/memo
    state: directory
    owner: root
    group: root
    mode: "0700"

- name: Déposer les secrets de Mémo
  ansible.builtin.template:
    src: memo.env.j2
    dest: /etc/memo/memo.env
    owner: root
    group: root
    mode: "0600"
  no_log: true
  notify: Redémarrer Mémo
```

Dans `roles/memo/templates/memo.service.j2`, ajoute sous la ligne `Environment=…` :

```ini
EnvironmentFile=/etc/memo/memo.env
```

```bash
ansible-playbook site.yml
ansible-playbook site.yml -v | grep -i jeton    # « censored » : le secret n'apparaît pas
docker exec web1 systemctl show memo -p EnvironmentFiles
```

> 💡 Mémo n'utilise pas encore ce jeton : il servira à authentifier les sauvegardes distantes. L'important ici est le chemin du secret, chiffré dans le dépôt, déchiffré à la volée, déposé en `600` et jamais affiché.
