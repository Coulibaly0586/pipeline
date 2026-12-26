## Le problème

Mots de passe de base de données, jetons d'API, clés : un playbook en a besoin, mais ils ne doivent **jamais** être versionnés en clair. Un secret poussé une fois reste dans l'historique Git (cours Git, chapitre 2).

## Ansible Vault

`ansible-vault` chiffre un fichier YAML (AES-256) avec un mot de passe. Le fichier chiffré **se versionne** sans risque ; Ansible le déchiffre à la volée au lancement.

| Commande | Rôle |
|---|---|
| `ansible-vault encrypt fichier.yml` | chiffrer un fichier existant |
| `ansible-vault view fichier.yml` | afficher le contenu déchiffré |
| `ansible-vault edit fichier.yml` | modifier (déchiffre, ouvre l'éditeur, rechiffre) |
| `ansible-vault rekey fichier.yml` | changer le mot de passe |

## Une convention qui aide

```
group_vars/web/
  vars.yml     memo_jeton: "{{ vault_memo_jeton }}"    ← lisible : on voit qu'il existe
  vault.yml    vault_memo_jeton: 9f2c…                  ← chiffré
```

Le nom de chaque secret se lit dans `vars.yml`, son contenu reste chiffré : un `grep memo_jeton` trouve où il est défini, sans rien révéler.

## Le mot de passe de Vault

- `--ask-vault-pass` : demandé à chaque lancement ;
- `vault_password_file` dans `ansible.cfg` : un fichier **hors du dépôt**, lisible par toi seul (`chmod 600`) ;
- en CI : un secret du dépôt (GitHub Actions) écrit dans un fichier temporaire.

> ⚠️ Ansible affiche les arguments des tâches en mode verbeux (`-v`) et en cas d'erreur. Une tâche qui manipule un secret prend **`no_log: true`** : sa sortie est masquée.
