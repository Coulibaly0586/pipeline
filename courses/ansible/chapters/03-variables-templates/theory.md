## Où mettre les variables

À côté de l'inventaire, Ansible lit automatiquement deux dossiers :

```
inventaire.ini
group_vars/
  all.yml        ← pour tous les serveurs
  web.yml        ← pour le groupe web
host_vars/
  web2.yml       ← pour web2 seulement
```

Quand une même variable est définie à plusieurs endroits, **la plus précise gagne** : `host_vars` l'emporte sur `group_vars/web`, qui l'emporte sur `group_vars/all`. Tout en haut, `-e "variable=valeur"` en ligne de commande l'emporte sur tout. (Ansible a 22 niveaux de priorité ; ces quatre-là suffisent au quotidien.)

## Les faits

Au début de chaque play, Ansible **collecte des faits** sur chaque serveur : système, version, adresses IP, mémoire, processeurs… Ils sont dans `ansible_facts` :

```bash
ansible web1 -m setup -a "filter=ansible_distribution*"
```

```yaml
{{ ansible_facts['distribution'] }}           # Ubuntu
{{ ansible_facts['distribution_version'] }}   # 24.04
{{ inventory_hostname }}                       # web1 : le nom dans l'inventaire (pas un fait)
```

## Les templates Jinja2

Le module `template` copie un fichier **après** avoir remplacé les `{{ variables }}` : un seul modèle, un fichier adapté à chaque serveur.

| Syntaxe | Rôle |
|---|---|
| `{{ variable }}` | insère une valeur |
| `{{ nom \| default('anonyme') }}` | un filtre : ici, une valeur par défaut |
| `{% if condition %} … {% endif %}` | une condition |
| `{% for x in liste %} … {% endfor %}` | une boucle |

Par convention, les templates finissent par `.j2` et vivent dans `templates/`.
