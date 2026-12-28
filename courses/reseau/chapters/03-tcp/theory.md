## Les ports

Une adresse IP désigne une machine ; un **port** (de 1 à 65 535) désigne un service sur cette machine. Un programme qui attend des connexions **écoute** sur un port : nginx sur 80 et 443, PostgreSQL sur 5432, Mémo sur 8080.

| Adresse d'écoute | Qui peut se connecter |
|---|---|
| `0.0.0.0:8080` | tout le monde, par n'importe quelle interface |
| `127.0.0.1:8080` | seulement la machine elle-même |
| `10.10.2.10:8080` | seulement par cette interface |

Une erreur classique : une application qui écoute sur `127.0.0.1` dans un conteneur. Elle marche « chez elle », mais personne d'autre ne la joint.

## Une connexion TCP

TCP garantit que les données arrivent, dans l'ordre. Avant tout échange, client et serveur se mettent d'accord : la **poignée de main en trois temps**.

```
client                                   serveur (port 80)
  │ ── SYN ─────────────────────────────► │   « je voudrais me connecter »
  │ ◄──────────────────────── SYN, ACK ── │   « d'accord »
  │ ── ACK ─────────────────────────────► │   connexion établie
  │ ── données (GET / HTTP/1.1) ────────► │
  │ ◄──────────────── données (200 OK) ── │
  │ ── FIN ─────────────────────────────► │   fermeture, dans chaque sens
  │ ◄──────────────────────────── FIN ── │
```

## Ouvert, fermé, filtré

| Réponse au SYN | État du port | Ce que voit le client |
|---|---|---|
| `SYN, ACK` | **ouvert** : un programme écoute | connexion établie |
| `RST` | **fermé** : la machine répond, personne n'écoute | `Connection refused`, immédiatement |
| rien | **filtré** (un pare-feu jette le paquet) ou machine absente | délai dépassé, au bout de longues secondes |

*Refused* est une bonne nouvelle pour le dépannage : le chemin réseau marche, c'est le service qui manque. *Timeout* oriente vers un pare-feu, une route, une machine arrêtée.

## Les outils

| Outil | Pour |
|---|---|
| `ss -tlnp` | les ports TCP en écoute, et quel programme (`-t` TCP, `-l` en écoute, `-n` numérique, `-p` programme) |
| `ss -tan` | toutes les connexions et leur état (`ESTAB`, `TIME-WAIT`…) |
| `nc -zv hôte port` | tester un port, sans rien envoyer |
| `tcpdump` | capturer les paquets, et les enregistrer dans un fichier `.pcap` (lisible aussi avec Wireshark) |

Un conteneur n'a souvent aucun de ces outils (l'image de Mémo n'a pas `ss`). On lance alors un conteneur d'outils **dans son espace réseau** : `docker run --network container:<conteneur> nicolaka/netshoot ss -tlnp` voit exactement ce que voit le conteneur.
