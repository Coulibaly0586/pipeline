## Une adresse, un réseau

Une adresse IPv4 tient sur 32 bits, écrits en quatre nombres de 0 à 255 : `10.10.1.20`. Le **masque** dit quelle partie désigne le **réseau** et quelle partie désigne la **machine** dans ce réseau. En notation **CIDR**, on écrit le nombre de bits du réseau après une barre :

| Notation | Réseau | Adresses de machines | Combien |
|---|---|---|---|
| `10.10.1.0/24` | les 24 premiers bits : `10.10.1` | `10.10.1.1` à `10.10.1.254` | 254 |
| `10.10.0.0/16` | `10.10` | `10.10.0.1` à `10.10.255.254` | 65 534 |
| `10.10.1.0/28` | `10.10.1.0` à `10.10.1.15` | `10.10.1.1` à `10.10.1.14` | 14 |

La première adresse désigne le réseau lui-même, la dernière sert à la diffusion (*broadcast*) : ni l'une ni l'autre ne va à une machine.

Les plages `10.0.0.0/8`, `172.16.0.0/12` et `192.168.0.0/16` sont **privées** : elles ne sont jamais routées sur Internet, chacun peut les utiliser chez soi (c'est ce que font Docker, les box et les clouds).

## Joindre une machine

Pour envoyer un paquet, une machine regarde sa **table de routage** :

```
$ ip route
default via 10.10.1.1 dev eth0            tout le reste : par la passerelle
10.10.1.0/24 dev eth0 scope link          mon réseau : directement, sur eth0
```

- Si la destination est **dans un réseau directement relié**, le paquet part directement vers elle.
- Sinon, il part vers la **passerelle** (*gateway*), qui le fait suivre… si elle sait où l'envoyer.

## Les réseaux de Docker

Docker Compose crée des réseaux **isolés** les uns des autres : deux conteneurs ne se parlent que s'ils ont un réseau en commun. On découpe ainsi une application par rôle :

```
        front 10.10.1.0/24                    back 10.10.2.0/24
 ┌──────────────────────────┐          ┌──────────────────────────┐
 │ outils 10.10.1.20         │          │ memo   10.10.2.10        │
 │                 proxy 10.10.1.10 ═══ 10.10.2.2 proxy            │
 └──────────────────────────┘          └──────────────────────────┘
```

Le poste `outils` (le client) ne peut pas joindre Mémo : aucun réseau en commun. Le `proxy` est relié aux deux, avec une adresse dans chacun : c'est lui qui fera le lien, au chapitre 4.

Tout au long du cours, le conteneur **outils** (l'image *netshoot*) sert de poste de travail réseau : `ip`, `dig`, `curl`, `nc`, `tcpdump`, `openssl`, `nft` y sont déjà installés.
