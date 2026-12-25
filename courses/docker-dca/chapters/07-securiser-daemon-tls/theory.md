Par défaut, le daemon écoute **uniquement sur le socket Unix local** `/var/run/docker.sock` : c'est sûr. Pour piloter Docker **à distance**, on l'ouvre en **TCP**. Ports conventionnels :

- **2375** : TCP **non chiffré**. Quiconque y accède est **root** sur le serveur. Jamais en production.
- **2376** : TCP **avec TLS**.

**mTLS (TLS mutuel)** : le serveur prouve son identité au client, **et** le client prouve la sienne au serveur.

## Les 3 jeux de certificats

| Fichier | Rôle | Où |
|---|---|---|
| `ca.pem` (+ `ca-key.pem`, **secret**) | autorité de certification : signe les deux autres | serveur et client |
| `server-cert.pem` + `server-key.pem` | identité du **daemon** | serveur |
| `cert.pem` + `key.pem` | identité du **client** | client |

> ⚠️ **`ca-key.pem` ne quitte jamais la machine qui a créé la CA.** Avec elle, n'importe qui peut fabriquer un certificat client valide.

## Les options du daemon

- `tlsverify: true` : **vérification mutuelle**, le client doit présenter un certificat signé par la CA ;
- `tlscacert`, `tlscert`, `tlskey` : chemins des certificats ;
- `hosts` : où écouter.

> ⚠️ **Piège Debian / Ubuntu** : l'unité systemd lance déjà `dockerd -H fd://`. Mettre `hosts` dans `daemon.json` crée un **conflit, et le daemon ne démarre pas**. Il faut un override systemd qui retire le `-H`. La ligne `ExecStart=` vide est obligatoire : elle efface l'ancienne valeur avant d'en définir une nouvelle.

## Alternatives

- Les **contextes** : `docker context create … --docker "host=tcp://…,ca=…,cert=…,key=…"` puis `docker context use`.
- **SSH**, sans TLS : `DOCKER_HOST=ssh://user@vm`.
