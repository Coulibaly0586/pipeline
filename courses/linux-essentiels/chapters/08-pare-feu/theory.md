## Le principe

Un pare-feu décide quels paquets réseau passent. La règle d'or pour un serveur : **tout refuser en entrée, puis ouvrir uniquement ce qui doit l'être**. En sortie, on autorise en général tout (mises à jour, appels d'API).

Sous Linux, le filtrage est fait par le noyau (**netfilter**, piloté par `nftables`). On utilise un outil plus simple par-dessus :

| Distribution | Outil |
|---|---|
| Ubuntu, Debian | **ufw** (Uncomplicated Firewall) |
| Rocky, Alma, RHEL | **firewalld** (`firewall-cmd`) |

## ufw en cinq commandes

```bash
sudo ufw default deny incoming     # tout refuser en entrée
sudo ufw default allow outgoing    # tout autoriser en sortie
sudo ufw allow OpenSSH             # profil applicatif : port 22/tcp
sudo ufw allow 80/tcp              # HTTP
sudo ufw enable
sudo ufw status verbose
```

> ⚠️ **Autorise SSH avant `ufw enable`.** Sinon, sur un serveur distant, ta session est coupée et tu ne peux plus te reconnecter (il reste la console de l'hébergeur).

## Défense en profondeur

Mémo n'a **pas** besoin d'être joignable depuis l'extérieur : seul nginx lui parle, sur la même machine. On le protège deux fois :

1. il n'écoute que sur **127.0.0.1** (la boucle locale) : impossible à joindre depuis le réseau, même sans pare-feu ;
2. le port 8080 n'est **pas** ouvert dans le pare-feu.

Si l'une des deux protections saute par erreur, l'autre tient encore.

```bash
ss -ltn        # « 127.0.0.1:8080 » = local seulement ; « 0.0.0.0:80 » = toutes les interfaces
```
