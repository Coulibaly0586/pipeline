## Pourquoi des noms

Une adresse change (nouveau serveur, nouveau conteneur) ; un nom reste. Le **DNS** traduit les noms en adresses, et bien plus : où envoyer le courrier, quel serveur fait autorité, des preuves de propriété d'un domaine.

```
outils ── « www.memo.lab ? » ──► résolveur ── « www.memo.lab ? » ──► serveur qui fait autorité sur memo.lab
       ◄── 10.10.1.10 ─────────           ◄── CNAME proxy.memo.lab, A 10.10.1.10
```

- Le **résolveur** cherche la réponse pour le client, et la garde en **cache** pendant sa durée de vie (TTL).
- Le serveur **qui fait autorité** (*authoritative*) détient la **zone** : le fichier qui décrit tous les noms d'un domaine.

## Les enregistrements

| Type | Rôle | Exemple |
|---|---|---|
| `SOA` | l'en-tête de la zone : serveur principal, contact, **numéro de série** | `2026122701` |
| `NS` | les serveurs qui font autorité | `ns.memo.lab.` |
| `A` / `AAAA` | un nom → une adresse IPv4 / IPv6 | `proxy → 10.10.1.10` |
| `CNAME` | un nom → un autre nom (un alias) | `www → proxy` |
| `MX` | où envoyer le courrier du domaine | `10 mail.memo.lab.` |
| `TXT` | du texte libre : preuves de propriété, politiques de courrier (SPF) | `"v=spf1 -all"` |

Le **TTL** (en secondes) dit combien de temps une réponse peut rester en cache. Court, un changement se propage vite ; long, on soulage les serveurs. Avant une migration, on le **baisse** quelques jours à l'avance.

Le **numéro de série** du SOA doit **augmenter** à chaque modification : c'est ainsi que les serveurs secondaires (et ici, CoreDNS) savent que la zone a changé. Une convention courante : `AAAAMMJJnn`.

## Lire une réponse de dig

```
;; ->>HEADER<<- opcode: QUERY, status: NOERROR       NOERROR, NXDOMAIN, SERVFAIL…
;; ANSWER SECTION:
www.memo.lab.     60   IN   CNAME   proxy.memo.lab.
proxy.memo.lab.   60   IN   A       10.10.1.10        nom, TTL, classe, type, valeur
```

| Symptôme | Ce qu'il veut dire |
|---|---|
| `status: NXDOMAIN` | le serveur répond : ce nom **n'existe pas** |
| `status: SERVFAIL` | le serveur n'arrive pas à répondre (zone cassée, amont injoignable) |
| `connection timed out; no servers could be reached` | **personne** ne répond : serveur arrêté, mauvaise adresse, port 53 filtré |

## Dans Docker

Dans un réseau de Compose, chaque conteneur interroge le **DNS intégré** de Docker (`127.0.0.11`), qui connaît les noms des services (`memo`, `proxy`). Avec l'option `dns:`, Docker lui fait transmettre les autres questions au serveur indiqué : ici, notre **CoreDNS**, qui fait autorité sur `memo.lab`.
