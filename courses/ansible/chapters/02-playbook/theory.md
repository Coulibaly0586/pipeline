## Un playbook

Un **playbook** est un fichier YAML qui contient des **plays**. Chaque play vise des serveurs de l'inventaire et leur applique des **tâches**, dans l'ordre :

```yaml
- name: Serveurs web          # un play
  hosts: web                  # sur quels serveurs
  become: true                # avec sudo
  tasks:
    - name: Installer nginx   # une tâche = un module + ses arguments
      ansible.builtin.apt:
        name: nginx
        state: present
```

- Les modules s'écrivent avec leur **nom complet** (`ansible.builtin.apt`) : on sait d'où ils viennent, et ansible-lint l'exige.
- Chaque tâche a un `name` : c'est lui qui s'affiche pendant l'exécution.
- Ansible exécute chaque tâche sur **tous** les serveurs du play avant de passer à la suivante.

## Lire le récapitulatif

```
PLAY RECAP ****************************************************
web1 : ok=3  changed=1  unreachable=0  failed=0  skipped=0
```

| Compteur | Signification |
|---|---|
| `ok` | tâche exécutée, rien à changer : l'état voulu était déjà là |
| `changed` | Ansible a modifié le serveur |
| `failed` | erreur : Ansible s'arrête pour ce serveur |
| `unreachable` | connexion SSH impossible |

## Idempotence et mode prévisualisation

Un bon playbook relancé une deuxième fois affiche **`changed=0`** : tout est déjà conforme. C'est le test le plus simple de sa qualité.

- `--check` : simule, sans rien modifier, et dit ce qui **changerait**.
- `--diff` : montre le détail des fichiers modifiés.
- `--syntax-check` : vérifie seulement la syntaxe.

> ⚠️ Les modules `command` et `shell` exécutent une commande à chaque fois : ils ne sont pas idempotents par nature. On préfère toujours un module dédié (`apt`, `copy`, `service`…), et sinon on les encadre (`creates:`, `changed_when:`).
