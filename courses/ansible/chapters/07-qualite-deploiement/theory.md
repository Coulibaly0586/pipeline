## ansible-lint

`ansible-lint` relit les playbooks et les rôles comme un collègue exigeant : modules sans nom complet (FQCN), tâches sans `name`, droits de fichiers implicites (`mode` absent), `command` sans `changed_when`, variables de rôle sans préfixe, YAML mal formé… Il tourne en local et en CI, comme actionlint pour GitHub Actions.

```bash
ansible-lint                 # tout le projet
ansible-lint --fix           # corrige ce qui peut l'être automatiquement
```

## Déployer sans coupure

Par défaut, Ansible applique chaque tâche à **tous** les serveurs en même temps : si la nouvelle version casse, les deux serveurs tombent ensemble.

```yaml
- name: Serveurs web de Mémo
  hosts: web
  serial: 1                  # un serveur à la fois
  max_fail_percentage: 0     # une seule erreur : on arrête tout
```

Avec `serial: 1`, Ansible déroule **tout le play** sur `web1`, puis sur `web2`. Une vérification de santé à la fin du play (`post_tasks`) garantit qu'un serveur répond avant de passer au suivant : derrière un répartiteur de charge, l'autre serveur continue de servir les visiteurs pendant ce temps.

```yaml
  post_tasks:
    - name: Mémo répond sur ce serveur
      ansible.builtin.uri:
        url: http://127.0.0.1/sante
      register: sante
      until: sante.status == 200
      retries: 10
      delay: 2
```

## Les tags

Les **tags** permettent de ne lancer qu'une partie d'un playbook :

```bash
ansible-playbook site.yml --list-tags
ansible-playbook site.yml --tags memo        # seulement le rôle memo
ansible-playbook site.yml --skip-tags nginx
```

> 💡 En CI, on enchaîne : `ansible-lint`, `ansible-playbook --syntax-check`, puis un déploiement sur un environnement de test avant la production.
