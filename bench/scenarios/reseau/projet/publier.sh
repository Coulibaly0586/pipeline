# Étape 2 : le site stats dans le proxy (proxy/conf.d/stats.conf), et son certificat monté
# dans le service proxy de compose.yaml, à côté de ceux de Mémo :
#       - ./tls/stats.crt:/etc/nginx/tls/stats.crt:ro
#       - ./tls/stats.key:/etc/nginx/tls/stats.key:ro
docker compose up -d proxy
docker compose exec -T proxy nginx -t
docker compose exec -T outils curl -s --cacert /certs/ca.crt https://stats.memo.lab/sante
