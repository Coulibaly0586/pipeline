| Driver | Principe | Isolation | Usage |
|---|---|---|---|
| **bridge** | réseau virtuel privé **sur un même hôte** (switch Linux + NAT) | ✅ | **défaut**, la majorité des cas |
| **host** | le conteneur **partage la pile réseau de l'hôte** (pas de namespace net) | ❌ | performance maximale ; `-p` inutile (et ignoré) |
| **none** | **aucune** connectivité (juste `lo`) | totale | traitements isolés, sécurité |
| **overlay** | réseau **multi-hôtes** (tunnel VXLAN) | ✅ | **Swarm** |
| macvlan / ipvlan | le conteneur a une IP **sur le réseau physique** | | cas particuliers (vieilles applications) |

## Bridge par défaut ou bridge personnalisé ?

| | `bridge` (docker0) | bridge **créé par toi** |
|---|---|---|
| DNS entre conteneurs (par nom) | ❌ | ✅ |
| Isolation des autres stacks | ❌ tout le monde dessus | ✅ |
| Connexion / déconnexion à chaud | limitée | ✅ |

## Le choix pour Nourri

- **bridge personnalisé** (`nourri_web`, `nourri_internal`) : la communication entre Next.js, Strapi et PostgreSQL.
- **host** : non utilisé ; Traefik publiera ses propres ports.
- **overlay** : plus tard, avec Docker Swarm.

> ⚠️ Avec `--network host`, le conteneur écoute **directement** sur les ports de l'hôte : deux conteneurs ne peuvent pas utiliser le même port, et l'isolation réseau disparaît.
