Une solution possible : celle du banc d'essai, appliquée et vérifiée automatiquement à chaque modification du cours. La tienne peut être différente et tout aussi juste : ce sont les vérifications qui comptent.

## Les choix importants

- `stats` n'est que dans `back` : seul le proxy, relié aux deux réseaux, peut le joindre, et `outils` passe forcément par lui.
- Un certificat par service, avec le seul nom utile dans le SAN : nginx choisit lequel présenter grâce au SNI.
- `set $amont` + `resolver` : nginx relit l'adresse de `stats` dans le DNS de Docker au lieu de la figer au démarrage.
- Les règles de `stats` reprennent celles de Mémo, boucle locale comprise, sinon le healthcheck est jeté.

## Les fichiers

`compose.yaml (service ajouté)` :

```yaml
  stats:
    build: ./app
    environment:
      MEMO_VERSION: stats-1.0
    networks:
      back:
        ipv4_address: 10.10.2.20
    restart: unless-stopped
```

`commandes de l'étape 1` :

```bash
# Étape 1 : le service, son nom dans la zone, son certificat
# (le service stats est ajouté à compose.yaml avant « networks: », voir compose-stats.yaml)
docker compose up -d --build stats

# Le nom : un alias du proxy, et un numéro de série qui augmente
echo "stats   IN CNAME proxy" >> dns/memo.lab.zone
python3 - <<'PY'
import re
p = "dns/memo.lab.zone"
s = open(p, encoding="utf-8").read()
s = re.sub(r"(admin\.memo\.lab\. )(\d+)", lambda m: m.group(1) + str(int(m.group(2)) + 1), s)
open(p, "w", encoding="utf-8").write(s)
PY

# Le certificat : une clé (600), une demande, la signature par l'AC du lab pour 90 jours
cd tls
umask 077
openssl req -newkey rsa:2048 -nodes -keyout stats.key -out stats.csr -subj "/CN=stats.memo.lab"
umask 022
openssl x509 -req -in stats.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out stats.crt -days 90 -extfile stats.ext
openssl verify -CAfile ca.crt stats.crt
```

`tls/stats.ext` :

```text
subjectAltName = DNS:stats.memo.lab
extendedKeyUsage = serverAuth
```

`proxy/conf.d/stats.conf` :

```nginx
# stats.memo.lab : HTTP renvoie vers HTTPS
server {
    listen 80;
    server_name stats.memo.lab;
    return 301 https://$host$request_uri;
}

# HTTPS, avec le certificat de stats (choisi par SNI)
server {
    listen 443 ssl;
    http2 on;
    server_name stats.memo.lab;

    ssl_certificate     /etc/nginx/tls/stats.crt;
    ssl_certificate_key /etc/nginx/tls/stats.key;
    ssl_protocols       TLSv1.2 TLSv1.3;
    add_header Strict-Transport-Security "max-age=31536000" always;

    location / {
        set $amont http://stats:8080;
        proxy_pass $amont;
        proxy_set_header Host              $host;
        proxy_set_header X-Real-IP         $remote_addr;
        proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 2s;
        proxy_read_timeout    2s;
    }
}
```

`commandes de l'étape 2` :

```bash
# Étape 2 : le site stats dans le proxy (proxy/conf.d/stats.conf), et son certificat monté
# dans le service proxy de compose.yaml, à côté de ceux de Mémo :
#       - ./tls/stats.crt:/etc/nginx/tls/stats.crt:ro
#       - ./tls/stats.key:/etc/nginx/tls/stats.key:ro
docker compose up -d proxy
docker compose exec -T proxy nginx -t
docker compose exec -T outils curl -s --cacert /certs/ca.crt https://stats.memo.lab/sante
```

`pare-feu/stats.nft` :

```text
table inet filtre
delete table inet filtre

table inet filtre {
  chain entree {
    type filter hook input priority 0; policy accept;
    iif "lo" accept
    ct state established,related accept
    tcp dport 8080 ip saddr 10.10.2.2 accept
    tcp dport 8080 drop
  }
}
```

`commandes de l'étape 3` :

```bash
# Étape 3 : les règles de stats (pare-feu/stats.nft), chargées par le script du chapitre 6
./pare-feu/appliquer.sh stats
docker compose exec -T intrus nc -zv -w 3 10.10.2.20 8080 || echo "jeté, comme prévu"
```
