## Pourquoi des clés ?

Un mot de passe se devine, se réutilise et se vole. Un serveur exposé sur Internet reçoit des **milliers** de tentatives par jour. L'authentification par **clé** est la norme :

- une **clé privée** (`~/.ssh/id_ed25519`) qui ne quitte **jamais** ton poste, protégée par une phrase de passe ;
- une **clé publique** (`id_ed25519.pub`), que tu déposes sur chaque serveur dans `~/.ssh/authorized_keys`.

À la connexion, le serveur envoie un défi que seule la clé privée peut signer. Rien de secret ne transite.

| Algorithme | Avis |
|---|---|
| **ed25519** | ✅ moderne, court, rapide : le choix par défaut |
| RSA 4096 | ✅ acceptable pour les vieux systèmes |
| DSA, RSA 1024 | ❌ obsolètes |

## Les droits comptent

SSH **refuse** une clé si les droits sont trop ouverts : `~/.ssh` en `700`, `authorized_keys` et la clé privée en `600`.

## Durcir le serveur

La configuration de `sshd` est dans `/etc/ssh/sshd_config`, et les fichiers de `/etc/ssh/sshd_config.d/` y sont inclus **en premier, dans l'ordre alphabétique**. Pour chaque option, sshd garde **la première valeur lue** : un fichier `10-…` l'emporte donc sur `50-cloud-init.conf`.

```
PasswordAuthentication no        # clés uniquement
KbdInteractiveAuthentication no  # pas de mot de passe déguisé
PermitRootLogin no               # on se connecte en utilisateur, puis sudo
```

> ⚠️ **Ne te ferme pas la porte.** Vérifie la connexion par clé **dans un second terminal** avant de désactiver les mots de passe, et teste la configuration avec `sudo sshd -t` avant de recharger le service. La session ouverte reste active pendant un rechargement : c'est ton filet de sécurité.

`sudo sshd -T` affiche la configuration **effective**, après toutes les inclusions.
