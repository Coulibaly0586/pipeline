# Étape 3 : les règles de stats (pare-feu/stats.nft), chargées par le script du chapitre 6
./pare-feu/appliquer.sh stats
docker compose exec -T intrus nc -zv -w 3 10.10.2.20 8080 || echo "jeté, comme prévu"
