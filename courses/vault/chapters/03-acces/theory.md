## Tout est refusé par défaut

Un jeton n'a que les droits de ses **politiques**. Sans politique qui l'autorise, tout chemin est refusé (*deny*). Une politique s'écrit en HCL :

```hcl
# Mémo lit ses secrets, rien d'autre
path "secret/data/memo/*" {
  capabilities = ["read"]
}
```

| Capacité | Pour |
|---|---|
| `read` | lire (GET) |
| `create`, `update` | écrire un nouveau secret, en modifier un |
| `delete` | supprimer |
| `list` | lister les clés sous un chemin |
| `deny` | refuser, même si une autre politique autorise |
| `sudo` | les chemins réservés (une partie de `sys/`) |

Rappel du chapitre 2 : avec KV v2, la politique vise le chemin de l'**API** (`secret/data/…`, `secret/metadata/…`), pas celui du CLI.

`*` à la fin d'un chemin couvre tout ce qui commence ainsi ; `+` remplace un seul segment (`secret/data/+/config`).

## Les jetons

Toute authentification aboutit à un **jeton** : il porte des politiques et une **durée de vie** (TTL). Avant l'expiration, on peut le **renouveler**, jusqu'à une durée maximale (*max TTL*). Un jeton expiré ou révoqué ne sert plus à rien : c'est la meilleure limite aux dégâts d'une fuite.

Le jeton **root** n'a aucune limite : on ne s'en sert que pour l'installation, jamais dans une application.

## AppRole : l'identité d'une application

Une personne s'authentifie avec un mot de passe ou son SSO. Une application, avec **AppRole** : deux morceaux, comme un identifiant et un mot de passe.

| Morceau | Nature | Où il vit |
|---|---|---|
| `role_id` | fixe, peu sensible | dans la configuration du déploiement |
| `secret_id` | secret, à durée de vie limitée | livré séparément, au démarrage |

```
application ── role_id + secret_id ──► auth/approle/login ──► jeton (politique memo, 1 h)
```

Séparer les deux permet de les confier à deux chemins différents (le role_id dans l'image ou la configuration, le secret_id injecté par le pipeline de déploiement) : il faut les deux pour obtenir un jeton.

Sur Kubernetes, on utiliserait plutôt la méthode **kubernetes** : le compte de service du pod sert d'identité, sans aucun secret à livrer.
