## Pourquoi des rôles

Un `site.yml` de 300 lignes devient vite illisible, et on ne peut pas réutiliser une partie ailleurs. Un **rôle** regroupe tout ce qu'il faut pour un composant, dans une arborescence standard :

```
roles/
└── memo/
    ├── defaults/main.yml    ← valeurs par défaut (priorité la plus basse : faciles à surcharger)
    ├── tasks/main.yml       ← les tâches
    ├── handlers/main.yml    ← les handlers
    ├── templates/           ← les templates .j2 (trouvés sans chemin)
    └── files/               ← les fichiers copiés tels quels
```

Le playbook ne fait plus que dire **quels rôles** appliquer **où** :

```yaml
- name: Serveurs web de Mémo
  hosts: web
  become: true
  roles:
    - memo
    - nginx
```

- `ansible-galaxy role init memo` crée l'arborescence complète.
- Les variables d'un rôle sont **préfixées** par son nom (`memo_port`, `memo_dossier`) : pas de collision entre rôles, et ansible-lint le vérifie.
- Des milliers de rôles et de collections sont publiés sur **Ansible Galaxy** ; on les installe avec `ansible-galaxy` et un fichier `requirements.yml`.

## Les boucles

```yaml
- name: Créer les dossiers
  ansible.builtin.file:
    path: "{{ item }}"
    state: directory
  loop:
    - /srv/memo/app
    - /srv/memo/data
```

`item` prend chaque valeur de la liste ; une liste de dictionnaires permet plusieurs paramètres par élément (`item.path`, `item.mode`).
