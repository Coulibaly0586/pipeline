## Ne pas mettre Vault dans le code

L'application pourrait appeler l'API de Vault elle-même : se connecter avec AppRole, renouveler son jeton, relire ses secrets quand ils changent. C'est beaucoup de code, à refaire dans chaque langage.

**Vault Agent** le fait à sa place, à côté d'elle :

```
                  ┌──────────── Vault Agent ────────────┐
 agent/role_id ─► │ auto_auth : AppRole → jeton          │ ◄──► Vault
 agent/secret_id  │ renouvelle le jeton avant expiration │
                  │ template : secret → rendu/memo.env   │ ──► l'application lit un fichier
                  └──────────────────────────────────────┘
```

L'application ne connaît **ni Vault, ni jeton** : elle lit un fichier, comme avant. On peut changer de gestionnaire de secrets sans toucher à son code.

## Les modèles

Un modèle (syntaxe *consul-template*, celle des templates de Go) décrit le fichier à produire :

```
{{ with secret "secret/data/memo/config" }}
MEMO_API_CLE={{ .Data.data.api_cle }}
{{ end }}
```

- `secret "…"` lit un chemin de l'API (encore `data/` pour KV v2) ;
- `.Data.data` : pour KV v2, les valeurs sont un niveau plus bas que les métadonnées ;
- l'agent **relit** les secrets statiques à intervalle régulier (`static_secret_render_interval`, 5 minutes par défaut) et réécrit le fichier s'ils ont changé.

## Prendre en compte un changement

Réécrire le fichier ne suffit pas toujours : beaucoup d'applications ne lisent leur configuration qu'au démarrage. Trois façons de faire :

| Façon | Comment |
|---|---|
| l'application relit le fichier | le plus simple, si elle le permet |
| `command` dans le bloc `template` | l'agent lance une commande après chaque rendu (`systemctl reload memo`) |
| mode `exec` | l'agent lance lui-même l'application, avec les secrets en variables d'environnement, et la redémarre quand ils changent |

## Et sur Kubernetes ?

Le même principe, avec d'autres outils : l'**injecteur** de Vault ajoute un conteneur Vault Agent dans le pod, ou le **Vault Secrets Operator** recopie les secrets de Vault dans des Secrets Kubernetes. L'authentification passe alors par le compte de service du pod (méthode `kubernetes`), sans secret_id à livrer.
