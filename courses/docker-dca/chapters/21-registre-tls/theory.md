## Pourquoi des certificats ?

- L'authentification par mot de passe **ne suffit pas seule** : en HTTP, le mot de passe circule en clair à chaque requête.
- TLS **chiffre** les échanges et **garantit l'identité** du registre.
- **Docker vérifie le certificat du registre avant chaque push ou pull.** Un certificat signé par une autorité inconnue donne : `x509: certificate signed by unknown authority`.

## Les fichiers

| Fichier | Où | Rôle |
|---|---|---|
| `ca.crt` | **client** : `/etc/docker/certs.d/<registre>:<port>/ca.crt` | faire confiance à l'autorité qui a signé le registre |
| `domain.crt` + `domain.key` | **serveur du registre** | identité du registre |
| `client.cert` + `client.key` (optionnel) | client, même dossier | mTLS : le client prouve aussi son identité |

> ⚠️ Le dossier de `certs.d/` porte **exactement** le nom utilisé dans les images, port compris : `registry.nourri.local:5000`. Une faute et Docker ne trouve pas la CA. En revanche, **pas besoin de redémarrer Docker** : les certificats sont relus à chaque opération.

## Les variables du registre

- `REGISTRY_HTTP_TLS_CERTIFICATE=/certs/domain.crt`
- `REGISTRY_HTTP_TLS_KEY=/certs/domain.key`
- En production, on utilise souvent le port 443 : `REGISTRY_HTTP_ADDR=0.0.0.0:443`.

À partir de ce chapitre, ton registre « de production » s'appelle `registry.nourri.local:5000`, en HTTPS et avec authentification.
