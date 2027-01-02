#!/usr/bin/env bash
# Contre-test : le bon nom dans CN, mais un autre dans subjectAltName (à refuser)
source "$(dirname "$0")/lib.sh"
E=05-certificats/steps
run_block $E/01-autorite.md bash 0
run_block $E/01-autorite.md bash 1
printf 'basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature\nextendedKeyUsage=serverAuth\nsubjectAltName=DNS:www.clinique-akwaba.example\n' > pki/serveur.ext
./labo openssl x509 -req -in pki/serveur.csr -CA pki/racine.crt -CAkey pki/racine.key -days 90 -sha256 -extfile pki/serveur.ext -out tls/serveur/serveur.crt
