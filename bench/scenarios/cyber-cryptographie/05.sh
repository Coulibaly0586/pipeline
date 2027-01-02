#!/usr/bin/env bash
# Chapitre 5 : l'autorité, le certificat, le site en TLS et ses trois pannes
source "$(dirname "$0")/lib.sh"
E=05-certificats/steps
printf 'basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature\nextendedKeyUsage=serverAuth\nsubjectAltName=DNS:rdv.clinique-akwaba.example\n' > pki/serveur.ext
run_block $E/01-autorite.md bash 2
run_block $E/02-tls.md bash 0
for _ in $(seq 20); do docker exec crypto-site nginx -t > /dev/null 2>&1 && break; sleep 1; done
run_block $E/02-tls.md bash 1
run_block $E/02-tls.md bash 2 2>&1 | tee pannes.tmp
[ "$(grep -oE '^error [0-9]+' pannes.tmp | xargs)" = "error 20 error 62 error 10" ] && rm pannes.tmp      # dans l'ordre du cours
printf 'erreur,cause\n20,autorite_inconnue\n62,nom_different\n10,expire\n' > tls/diagnostics.csv
