## Pourquoi Ansible

Configurer un serveur à la main (installer nginx, créer un utilisateur, copier un fichier), c'est dix commandes. Sur vingt serveurs, c'est deux cents commandes, des oublis, et des serveurs qui ne se ressemblent plus. Ansible décrit **l'état voulu** dans des fichiers YAML versionnés, et l'applique partout, de la même façon.

| | Terraform | Ansible |
|---|---|---|
| Rôle | **créer** l'infrastructure (serveurs, réseaux, DNS) | **configurer** ce qui tourne dessus (paquets, fichiers, services) |
| Style | déclaratif, avec un state | déclaratif par module, sans state |

Les deux se complètent : Terraform crée les serveurs, Ansible les configure.

## Comment il fonctionne

```
ta machine (nœud de contrôle)                 serveurs gérés
  ansible.cfg, inventaire, playbooks  ──SSH──►  web1, web2…
                                                (Python, rien d'autre)
```

- **Sans agent** : Ansible se connecte en SSH, envoie un petit programme Python (un **module**), l'exécute, puis le supprime. Rien à installer sur les serveurs, à part Python.
- L'**inventaire** liste les serveurs et les range en **groupes** (`web`, `db`…).
- Un **module** fait une chose précise : `apt` installe un paquet, `copy` copie un fichier, `service` gère un service.
- Les modules sont **idempotents** : ils ne changent quelque chose que si l'état actuel n'est pas l'état voulu. Relancer ne casse rien.

## Les commandes ad hoc

```bash
ansible <groupe> -m <module> -a "<arguments>"
ansible all -m ping                    # Ansible peut-il se connecter et lancer Python ?
ansible web -m command -a "uptime"
```

Pratique pour une vérification rapide ; tout ce qui doit durer va dans un **playbook** (chapitre 2).

> ⚠️ Les serveurs de ce cours sont des conteneurs de test, sur ta machine. On y désactive la vérification de la clé d'hôte SSH pour aller vite : **jamais** sur de vrais serveurs, où elle protège d'une usurpation.
