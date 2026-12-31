## Le YAML, la langue des fichiers de configuration

Docker Compose, Kubernetes, Ansible, GitHub Actions : la configuration des outils DevOps est en YAML. En Python, on la lit avec PyYAML :

```python
from pathlib import Path
import yaml

config = yaml.safe_load(Path("instances.yaml").read_text(encoding="utf-8"))
```

> ⚠️ **`yaml.safe_load`, jamais `yaml.load`** sans précaution : un YAML peut demander la construction d'objets Python arbitraires (`!!python/object/apply:os.system`). Lire un fichier de configuration ne doit jamais pouvoir exécuter de commande.

`pathlib` manipule les chemins sans bricoler des chaînes : `Path("config") / "instances.yaml"`, `chemin.exists()`, `chemin.read_text()`.

## Valider avant d'utiliser

Un fichier de configuration est écrit par des humains : il **sera** faux un jour. Mieux vaut le refuser tout de suite, avec un message qui dit **où** est l'erreur, que planter plus loin avec un `KeyError: 'url'` incompréhensible.

```python
for numero, instance in enumerate(config.get("instances") or [], start=1):
    if "url" not in instance:
        raise ConfigInvalide(f"{chemin} : l'instance {numero} n'a pas d'url")
```

Une configuration invalide, c'est une **mauvaise utilisation** : le code 2, comme une option inconnue.

## Un code de sortie qui résume

Un outil qui vérifie plusieurs instances doit pouvoir être utilisé par un script, une tâche planifiée ou une CI : son **code de sortie** résume le tout.

| Code | Sens |
|---|---|
| `0` | toutes les instances répondent |
| `1` | au moins une est injoignable |
| `2` | la configuration est invalide |

Dans la sortie JSON, chaque instance donne son nom, son adresse, son statut et son nombre de notes : de quoi alimenter un tableau de bord ou une alerte.
