---
title: Chiffrer le jeton de Mémo
points: 40
checks:
  - name: "group_vars/web/vault.yml est chiffré"
    run: |-
      head -n 1 group_vars/web/vault.yml
    expect:
      matches: "^\\$ANSIBLE_VAULT;1\\.1;AES256"
  - name: "Ansible sait le déchiffrer (mot de passe fourni par ansible.cfg)"
    run: |-
      ansible-vault view group_vars/web/vault.yml 2> /dev/null | grep -c "^vault_memo_jeton:"
    expect:
      equals: "1"
  - name: "vars.yml nomme le secret sans le révéler"
    run: |-
      grep -c 'memo_jeton: "{{ vault_memo_jeton }}"' group_vars/web/vars.yml
    expect:
      equals: "1"
  - name: "Le fichier du mot de passe est lisible par toi seul"
    run: |-
      stat -c %a ~/.config/memo-ansible/vault-pass
    expect:
      equals: "600"
hints:
  - "git mv group_vars/web.yml group_vars/web/vars.yml si ton projet est versionné."
  - "vault_password_file accepte le ~ de ton dossier personnel."
---

Le mot de passe de Vault, **hors du projet**, lisible par toi seul :

```bash
mkdir -p ~/.config/memo-ansible
openssl rand -base64 32 > ~/.config/memo-ansible/vault-pass
chmod 600 ~/.config/memo-ansible/vault-pass
```

Indique-le dans `ansible.cfg`, dans la section `[defaults]` :

```ini
vault_password_file = ~/.config/memo-ansible/vault-pass
```

Les variables du groupe `web` deviennent un dossier : les publiques d'un côté, les secrètes de l'autre.

```bash
mkdir -p group_vars/web
mv group_vars/web.yml group_vars/web/vars.yml
echo "vault_memo_jeton: $(openssl rand -hex 24)" > group_vars/web/vault.yml
ansible-vault encrypt group_vars/web/vault.yml
cat group_vars/web/vault.yml               # illisible
ansible-vault view group_vars/web/vault.yml
```

Ajoute à la fin de `group_vars/web/vars.yml` :

```yaml
memo_jeton: "{{ vault_memo_jeton }}"
```

> 💡 Dans un vrai projet, le dossier `~/.config/memo-ansible/` n'est jamais dans le dépôt, et `vault.yml`, lui, est versionné : il est chiffré.
