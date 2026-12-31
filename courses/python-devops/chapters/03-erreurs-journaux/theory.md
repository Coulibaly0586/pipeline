## Une trace n'est pas un message d'erreur

Mémo arrêté, et memoctl affiche quarante lignes de `Traceback`. Pour le développeur, c'est précieux ; pour la personne d'astreinte à 3 h du matin, c'est illisible. Un outil d'exploitation **attrape** les erreurs qu'il sait expliquer, et répond en une ligne :

```text
ERROR Mémo injoignable : http://127.0.0.1:8098 (connexion refusée)
```

Avec requests, les exceptions utiles sont :

| Exception | Cas |
|---|---|
| `requests.ConnectionError` | personne n'écoute, nom introuvable |
| `requests.Timeout` | pas de réponse dans le délai |
| `requests.HTTPError` | une réponse d'erreur (après `raise_for_status()`) |
| `requests.RequestException` | la mère de toutes : tout ce qui précède |

On les attrape **à un seul endroit**, dans `main()`, et on renvoie le code 1. Les erreurs qu'on ne sait pas expliquer (un bug), on les laisse remonter : leur trace est alors exactement ce qu'il faut.

## logging plutôt que print

```python
import logging

log = logging.getLogger("memoctl")

logging.basicConfig(level=logging.DEBUG if args.verbeux else logging.INFO,
                    format="%(levelname)s %(message)s")   # sur la sortie d'erreur, par défaut

log.debug("GET %s", url)                  # visible seulement avec -v
log.warning("tentative %d/%d échouée", n, total)
log.error("Mémo injoignable : %s", url)
```

| Niveau | Pour |
|---|---|
| `DEBUG` | le détail, pour comprendre (les requêtes envoyées) |
| `INFO` | ce qui s'est passé |
| `WARNING` | anormal, mais on continue |
| `ERROR` | l'opération a échoué |

`logging` écrit sur la **sortie d'erreur** : la sortie standard reste aux résultats (le JSON de `lister --json` ne se mélange jamais aux messages).

## Réessayer, mais pas n'importe comment

Une erreur réseau est souvent **passagère** : un redémarrage, un réseau saturé. Réessayer aussitôt, en boucle, aggrave la situation (des centaines de clients qui martèlent un serveur qui redémarre). La bonne pratique : **quelques** essais, avec une attente qui **double** à chaque fois (*exponential backoff*).

```python
for tentative in range(1, ESSAIS + 1):
    try:
        return requests.get(url, timeout=5)
    except (requests.ConnectionError, requests.Timeout) as erreur:
        if tentative == ESSAIS:
            raise
        log.warning("tentative %d/%d échouée : %s", tentative, ESSAIS, erreur)
        time.sleep(ATTENTE * 2 ** (tentative - 1))      # 0,5 s, puis 1 s…
```

On ne réessaie **pas** une erreur HTTP 404 ou 400 : la même requête donnera la même réponse.
