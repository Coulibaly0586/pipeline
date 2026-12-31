## Bash ou Python ?

Bash est imbattable pour enchaîner des commandes. Dès qu'il faut **manipuler des données** (du JSON, du YAML), **gérer finement les erreurs**, ou écrire quelque chose de **testable**, Python devient plus simple et plus sûr. C'est le langage des outils DevOps : Ansible, la CLI d'AWS, de nombreux exporteurs Prometheus et scripts de CI.

Dans ce cours, tu construis **memoctl**, l'outil d'exploitation de Mémo : vérifier sa santé, ajouter et lister des notes, surveiller plusieurs instances, sauvegarder, exposer des métriques.

## L'environnement virtuel

Installer des bibliothèques avec `sudo pip install` les mélange à celles du système (Ubuntu refuse d'ailleurs : *externally-managed-environment*). Deux outils qui demandent deux versions différentes de `requests` se marchent dessus.

Un **environnement virtuel** est un dossier qui contient son propre Python et ses propres bibliothèques, pour **un** projet :

```bash
python3 -m venv .venv            # crée l'environnement dans .venv/
source .venv/bin/activate        # l'active : python et pip sont maintenant ceux de .venv
pip install requests==2.32.3
deactivate                       # revient au Python du système
```

Sans l'activer, on peut aussi appeler directement `.venv/bin/python` et `.venv/bin/pip` : c'est ce que font les scripts et les tâches planifiées.

## Figer les dépendances

`pip install requests` installe la **dernière** version : celle d'aujourd'hui sur ta machine, une autre dans six mois sur le serveur. Un outil d'exploitation doit se comporter pareil partout. On **fige** les versions dans `requirements.txt` :

```text
requests==2.32.3
```

```bash
.venv/bin/pip install -r requirements.txt      # exactement ces versions
```

`requirements.txt` va dans Git ; `.venv/` n'y va **jamais** (il se recrée en une commande, et dépend de la machine).

## Parler à une API

```python
import requests

reponse = requests.get("http://127.0.0.1:8098/sante", timeout=5)
reponse.raise_for_status()           # une erreur HTTP (404, 500) devient une exception
donnees = reponse.json()             # le JSON, en dictionnaire Python
print(donnees["statut"])
```

Le `timeout` n'est pas facultatif : sans lui, un serveur qui ne répond pas bloque ton outil **indéfiniment**.
