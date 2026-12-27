#!/usr/bin/env bash
# Chapitre 6 : un intrus dans back, le pare-feu de Mémo, puis une panne réparée couche par couche
source "$(dirname "$0")/lib.sh"
step=06-filtrer/steps/01-pare-feu.md
block $step yaml 0 | inserer_avant compose.yaml "networks:"
docker compose up -d intrus
attendre_cmd 60 docker compose exec -T intrus curl -sf http://10.10.2.10:8080/sante
mkdir -p pare-feu
block $step text 0 > pare-feu/memo.nft
run_block $step bash 2
attendre_cmd 60 sain memo

# La panne, lancée comme le ferait l'élève, puis la réparation
step=06-filtrer/steps/02-depanner.md
run_block $step bash 0
sed -i 's/^www     IN A    10.10.1.99$/www     IN CNAME proxy/' dns/memo.lab.zone
serie_plus_un
attendre_cmd 60 resout www.memo.lab 10.10.1.10
attendre_cmd 90 sain memo
./pare-feu/appliquer.sh memo
run_block $step bash 1
block $step text 0 > rapports/depannage.txt
