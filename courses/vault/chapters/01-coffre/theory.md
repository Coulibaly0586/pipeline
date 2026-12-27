## Des secrets partout

Une application a besoin de secrets : le mot de passe de sa base, une clé d'API, un jeton de webhook. Sans outil dédié, ils finissent un peu partout :

| Où | Le problème |
|---|---|
| dans le code ou un `.env` commité | lisible par tous ceux qui ont le dépôt, et pour toujours dans l'historique |
| dans les variables de la CI | copié à la main, jamais changé, partagé par tous les pipelines |
| sur le serveur, dans un fichier | qui l'a lu ? quand l'a-t-on changé la dernière fois ? personne ne sait |

On appelle ça l'**étalement des secrets** (*secret sprawl*). Le jour d'une fuite, on ne sait ni ce qui a fui, ni comment tout changer vite.

Un **gestionnaire de secrets** les range au même endroit, chiffrés, et répond à trois questions : **qui** a le droit de lire quoi, **combien de temps** un secret reste valable, et **qui l'a lu**, quand.

## Vault

**Vault** (HashiCorp) est le gestionnaire de secrets le plus répandu. **OpenBao**, son fork sous licence libre (fondation Linux), s'utilise de la même façon : les commandes de ce cours s'y appliquent en remplaçant `vault` par `bao`.

```
                    ┌──────────────────── Vault ────────────────────┐
 application ──►    │ méthodes d'auth.   politiques    moteurs       │
 (jeton)            │ (token, AppRole,   (qui a droit  (KV, database,│
                    │  Kubernetes…)       à quoi)       transit…)    │
                    │ ─────────────── barrière chiffrée ──────────── │
                    │                stockage (raft)                 │
                    └────────────────────────────────────────────────┘
```

- **Moteurs de secrets** (*secrets engines*) : où et comment les secrets sont produits. `kv` les range ; `database` crée des identifiants à la demande ; `transit` chiffre sans rien stocker.
- **Méthodes d'authentification** : comment on prouve qui on est (un jeton, un couple AppRole pour une application, un compte de service Kubernetes…). Elles donnent toutes un **jeton**.
- **Politiques** : ce qu'un jeton a le droit de faire, chemin par chemin. Par défaut : rien.
- **Audit** : chaque requête est journalisée.

## Scellé, descellé

Tout ce que Vault écrit dans son stockage est chiffré par une **clé maîtresse**. Au démarrage, Vault ne la connaît pas : il est **scellé** (*sealed*) et ne sert aucun secret.

À l'initialisation, la clé est découpée en **parts** (partage de secret de Shamir) : par exemple 3 parts, dont 2 suffisent à la reconstituer. On les confie à des personnes différentes : aucune ne peut ouvrir le coffre seule.

```
vault operator init -key-shares=3 -key-threshold=2     # une seule fois, à la création
vault operator unseal <part 1>                         # progression 1/2
vault operator unseal <part 2>                         # descellé
```

Après **chaque redémarrage**, il faut recommencer. En production, on confie plutôt le descellement à un service de clés (KMS d'un cloud, HSM) : c'est l'**auto-unseal**.

> ⚠️ Dans ce lab, les parts et le jeton *root* sont rangés dans `init.json`, sur ta machine. En production : chaque part chez une personne différente (chiffrée avec sa clé PGP), et le jeton root révoqué dès que l'administration courante passe par des comptes nominatifs.

## Le mode serveur

`vault server -dev` démarre un Vault déjà descellé, en mémoire : pratique pour un essai, mais tout disparaît au redémarrage et rien ne ressemble à la production. Ce cours utilise le **mode serveur**, avec le **stockage intégré** (raft) sur un volume.
