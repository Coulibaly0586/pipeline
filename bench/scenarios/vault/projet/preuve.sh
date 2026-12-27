# Étape 3 : l'application de la Paie, avec SON identité (jamais le jeton root)
mkdir -p paie
./vault read -field=role_id auth/approle/role/paie/role-id > paie/role_id
umask 077
./vault write -f -field=secret_id auth/approle/role/paie/secret-id > paie/secret_id
umask 022

jeton=$(python3 -c "import json; print(json.dumps({'role_id': open('paie/role_id').read().strip(), 'secret_id': open('paie/secret_id').read().strip()}))" \
  | curl -s -X POST -d @- http://127.0.0.1:8200/v1/auth/approle/login | python3 -c "import json, sys; print(json.load(sys.stdin)['auth']['client_token'])")

VAULT_TOKEN="$jeton" ./vault kv get -field=cle_banque secret/paie/config > /dev/null
VAULT_TOKEN="$jeton" ./vault read database/creds/paie-lecture
VAULT_TOKEN="$jeton" ./vault write -field=ciphertext transit/encrypt/paie \
  plaintext="$(printf 'FR76 3000 6000 0112 3456 7890 189' | base64)" > paie/numero-chiffre.txt
