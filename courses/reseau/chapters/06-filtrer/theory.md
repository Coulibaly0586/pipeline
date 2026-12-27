## Un pare-feu au plus près

Les réseaux de Compose séparent déjà `front` et `back`. Mais **dans** `back`, tout le monde joint tout le monde : un conteneur compromis (ici, `intrus`) peut appeler Mémo directement, sans passer par le proxy, ses journaux et ses limites.

Un pare-feu sur Mémo n'accepte que ce qui doit arriver : le proxy, sur le port 8080.

## nftables

**nftables** est le pare-feu du noyau Linux (il remplace iptables). Les règles sont rangées dans des **tables** et des **chaînes** :

```
table inet filtre {                              inet : IPv4 et IPv6
  chain entree {
    type filter hook input priority 0;           les paquets qui ARRIVENT sur la machine
    policy accept;                               ce qui ne correspond à aucune règle
    iif "lo" accept                              la boucle locale (127.0.0.1) : toujours
    ct state established,related accept         les réponses aux connexions déjà acceptées
    tcp dport 8080 ip saddr 10.10.2.2 accept     le proxy, sur le port de Mémo
    tcp dport 8080 drop                          les autres, sur ce port : jetés
  }
}
```

- Les règles sont lues **dans l'ordre** : la première qui correspond décide.
- `drop` jette le paquet en silence (le client attend : *timeout*) ; `reject` répond un refus (le client sait aussitôt). `drop` en dit moins à un attaquant ; `reject` facilite le dépannage interne.
- Oublier `iif "lo" accept` casse tout ce qui passe par `127.0.0.1` : ici, le **healthcheck** de Mémo.

## Où vivent les règles

Chaque conteneur a son propre **espace de noms réseau** : ses interfaces, ses routes… et ses règles de pare-feu. On les pose depuis un conteneur d'outils qui rejoint cet espace, avec la capacité `NET_ADMIN` (Mémo, lui, n'a pas ce droit, et c'est tant mieux).

Ces règles vivent **en mémoire**, dans l'espace du conteneur : s'il redémarre, elles disparaissent. En production, on filtre plutôt sur l'hôte (`nftables.service`), dans le cloud (groupes de sécurité), ou dans Kubernetes (**NetworkPolicy**) : des règles déclarées, réappliquées toutes seules.

## Dépanner couche par couche

Face à « ça ne marche pas », on remonte les couches, de la plus basse à la plus haute, et on s'arrête à la première qui échoue :

| Couche | Question | Outil |
|---|---|---|
| nom | le nom donne-t-il la bonne adresse ? | `dig` |
| route | l'adresse est-elle joignable ? | `ip route`, `ping` |
| port | le port répond-il ? ouvert, refusé, filtré ? | `nc -zv` |
| TLS | le certificat est-il le bon, valide, de confiance ? | `openssl s_client`, `curl -v` |
| application | que répond-elle, que disent ses journaux ? | `curl -v`, `docker compose logs` |

Chaque étape **élimine** des causes. Changer trois choses à la fois au hasard, c'est ne jamais savoir laquelle a réparé.
