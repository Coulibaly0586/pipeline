## Les informations réseau d'un conteneur

- **Une adresse IP par réseau**, attribuée par l'IPAM dans le sous-réseau correspondant.
- **Des ports** : le port **interne** (où l'application écoute) et, éventuellement, le port **publié** sur l'hôte.

> ⚠️ Les IP des conteneurs **changent** à chaque recréation : on ne les écrit **jamais** en dur. On utilise le **DNS** (chapitre 25).

## Publier un port : `-p HOTE:CONTENEUR`

```
-p 8080:3000             toutes les interfaces de l'hôte : port 8080 → port 3000 du conteneur
-p 127.0.0.1:8080:3000   seulement en local
-p 3000                  port de l'hôte choisi au hasard
-P                       publie tous les EXPOSE sur des ports au hasard
```

Sous le capot : des règles **iptables / nftables (DNAT)** et le processus `docker-proxy`.

> ⚠️ Les ports publiés par Docker **contournent souvent le pare-feu UFW** de l'hôte : publier un port, c'est l'ouvrir. Et `EXPOSE` ne publie rien, il documente.

## Modes Ingress et Host (Swarm, au programme du DCA)

| | **Ingress** (défaut en Swarm) | **Host** |
|---|---|---|
| Fonctionnement | *routing mesh* : n'importe quel nœud répond et redirige | le conteneur utilise **directement** le port de l'hôte où il tourne |
| IP source du client | ❌ **masquée** | ✅ **visible** |
| Répartition de charge | ✅ automatique | ❌ |
| Contrainte | | **un seul conteneur par port** et par hôte |

```yaml
ports:
  - target: 443
    published: 443
    protocol: tcp
    mode: host        # ou ingress
```

## Le choix pour Nourri

- **Traefik en mode host** : point d'entrée unique, avec l'**IP du client visible** (logs, filtrage, limitation de débit).
- **Next.js et Strapi ne sont jamais exposés directement** ; PostgreSQL encore moins. Seul Traefik publiera 80 et 443.
