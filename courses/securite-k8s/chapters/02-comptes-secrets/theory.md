## Le jeton dans chaque pod

Par défaut, chaque pod reçoit le **jeton** de son compte de service, monté dans `/var/run/secrets/kubernetes.io/serviceaccount/token`. Avec lui, n'importe quel processus du pod peut parler à l'API Kubernetes, avec les droits du compte.

Un attaquant qui exploite une faille de l'application récupère donc ce jeton. Si le compte a des droits larges (lire les Secrets, créer des pods), il prend le contrôle du namespace, voire du cluster.

| Mesure | Effet |
|---|---|
| un **compte de service par application** | pas de droits partagés |
| `automountServiceAccountToken: false` | aucun jeton dans les pods qui ne parlent pas à l'API (la plupart des applications) |
| des **Roles minimaux** (cours Kubernetes, chapitre 7) | le jeton volé n'ouvre presque rien |

## Les Secrets ne sont pas chiffrés

Un Secret Kubernetes est seulement **encodé en base64** : quiconque peut le lire (`get secrets`) a le mot de passe en clair.

```bash
kubectl -n memo get secret memo-jeton -o jsonpath='{.data.jeton}' | base64 -d
```

- Les droits `get`, `list` et `watch` sur les Secrets sont les plus sensibles d'un cluster : `list` les donne **tous** d'un coup.
- Dans etcd, ils sont en clair par défaut : le **chiffrement au repos** se configure sur le serveur d'API (`EncryptionConfiguration`).
- Pour Git : jamais de Secret en clair, seulement chiffré (Sealed Secrets, SOPS) ou référencé (External Secrets, cours GitOps).

## Tester des droits

```bash
kubectl auth can-i get secrets -n memo --as=system:serviceaccount:memo:memo
kubectl auth can-i --list -n memo --as=system:serviceaccount:memo:memo
```

`--as` emprunte l'identité d'un compte : on vérifie ses droits **sans** avoir son jeton.
