## Statique ou dynamique

Un mot de passe **statique** (rangé dans KV) est partagé par toutes les instances, vit des années et se change à la main, en coordonnant tout le monde. S'il fuit, on ne sait pas d'où.

Un secret **dynamique** est créé **à la demande**, pour un seul client, avec une **durée de vie** :

```
Mémo ──(jeton memo)──► vault read database/creds/memo-lecture
                         │  CREATE ROLE "v-approle-memo-lec-…" … VALID UNTIL …
                         ▼
                    PostgreSQL          identifiants valables 1 h, propres à cette instance
```

| | Statique | Dynamique |
|---|---|---|
| qui le crée | une personne | Vault, à chaque demande |
| partagé | par tous | jamais : un compte par client |
| durée de vie | jusqu'à ce qu'on y pense | une heure, un jour |
| en cas de fuite | tout changer, partout | révoquer **un** bail |
| dans le journal de la base | toujours le même compte | on sait quelle instance a fait quoi |

## Le moteur database

On donne à Vault un compte administrateur de la base, puis on lui demande de **changer son mot de passe** (`rotate-root`) : plus personne ne le connaît, à part Vault. Chaque **rôle** de Vault décrit comment créer un compte :

```
creation_statements = CREATE ROLE "{{name}}" WITH LOGIN PASSWORD '{{password}}' VALID UNTIL '{{expiration}}';
                      GRANT SELECT ON ALL TABLES IN SCHEMA public TO "{{name}}";
default_ttl = 1h      max_ttl = 24h
```

Le moteur existe pour PostgreSQL, MySQL, MongoDB, Redis, Oracle… et d'autres moteurs font de même pour les clouds (AWS, Azure, GCP : des clés d'accès temporaires).

## Les baux

Tout secret dynamique est accompagné d'un **bail** (*lease*) : un identifiant, une durée, renouvelable.

```
vault lease lookup  <lease_id>                 durée restante
vault lease renew   <lease_id>                 prolonger (jusqu'au max_ttl)
vault lease revoke  <lease_id>                 Vault supprime le compte dans la base
vault lease revoke -prefix database/creds/memo-lecture    tous les comptes de ce rôle
```

À l'expiration, Vault supprime le compte tout seul. Et le jour d'un incident, `revoke -prefix` coupe tous les accès d'un rôle en une commande.
