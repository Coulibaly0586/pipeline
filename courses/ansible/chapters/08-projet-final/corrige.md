Une solution possible : celle du banc d'essai, appliquée et vérifiée automatiquement à chaque modification du cours. La tienne peut être différente et tout aussi juste : ce sont les vérifications qui comptent.

## Les choix importants

- web3 n'a besoin que d'une ligne dans l'inventaire : le playbook fait le reste.
- Le fichier de SSH est validé par `sshd -t` **avant** de remplacer l'ancien, et un handler recharge ssh.
- Le rôle est ajouté en tête de `site.yml` avec son tag : `- role: durcissement` / `tags: durcissement`.

## Les fichiers

`roles/durcissement/tasks/main.yml` :

```yaml
---
# Rôle de durcissement de SSH (solution de référence du projet final Ansible)
- name: SSH refuse les mots de passe et root, et n'accepte que l'utilisateur ansible
  ansible.builtin.template:
    src: 10-durcissement.conf.j2
    dest: /etc/ssh/sshd_config.d/10-durcissement.conf
    owner: root
    group: root
    mode: "0644"
    validate: /usr/sbin/sshd -t -f %s
  notify: Recharger ssh
```

`roles/durcissement/handlers/main.yml` :

```yaml
---
- name: Recharger ssh
  ansible.builtin.service:
    name: ssh
    state: reloaded
```

`roles/durcissement/templates/10-durcissement.conf.j2` :

```ini
# {{ ansible_managed }}
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
AllowUsers {{ ansible_user | default('ansible') }}
```
