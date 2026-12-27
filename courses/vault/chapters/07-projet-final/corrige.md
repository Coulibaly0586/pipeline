Une solution possible : celle du banc d'essai, appliquée et vérifiée automatiquement à chaque modification du cours. La tienne peut être différente et tout aussi juste : ce sont les vérifications qui comptent.

## Les choix importants

- Quatre chemins dans la politique, chacun avec la seule capacité utile : `read` pour KV et les comptes, `update` pour chiffrer et déchiffrer.
- `secret_id_num_uses=1` : un secret_id qui a servi ne vaut plus rien, une fuite après coup est inutile.
- La connexion `memo` est mise à jour avec le seul `allowed_roles` : Vault garde l'adresse et le mot de passe qu'il est seul à connaître.
- Les trois opérations de l'étape 3 sont faites avec le jeton AppRole de la Paie, jamais avec le jeton root : c'est ce que prouve l'audit.

## Les fichiers

`politiques/paie.hcl` :

```hcl
# La Paie lit ses secrets, rien d'autre
path "secret/data/paie/*" {
  capabilities = ["read"]
}

# Des comptes PostgreSQL en lecture seule, de 10 minutes
path "database/creds/paie-lecture" {
  capabilities = ["read"]
}

# Chiffrer et déchiffrer avec sa clé, sans pouvoir la tourner ni la lire
path "transit/encrypt/paie" {
  capabilities = ["update"]
}
path "transit/decrypt/paie" {
  capabilities = ["update"]
}
```

`commandes de l'étape 1` :

```bash
# Étape 1 : le secret de la Paie et sa politique (avec le jeton root)
./vault kv put secret/paie/config cle_banque="$(openssl rand -hex 20)"
./vault policy write paie - < politiques/paie.hcl

# Avant de confier la politique : ce qu'elle permet, et ce qu'elle refuse
jeton=$(./vault token create -policy=paie -no-default-policy -ttl=5m -field=token)
./vault token capabilities "$jeton" secret/data/paie/config      # read
./vault token capabilities "$jeton" secret/data/memo/config      # deny
./vault token revoke "$jeton"
```

`commandes de l'étape 2` :

```bash
# Étape 2 : l'identité de l'application, ses comptes PostgreSQL et sa clé de chiffrement
./vault write auth/approle/role/paie \
  token_policies=paie token_ttl=15m token_max_ttl=1h \
  secret_id_num_uses=1 secret_id_ttl=1h

# La connexion memo sert maintenant deux rôles (Vault garde l'adresse et le mot de passe)
./vault write database/config/memo allowed_roles=memo-lecture,paie-lecture
./vault write database/roles/paie-lecture \
  db_name=memo default_ttl=10m max_ttl=1h \
  creation_statements="CREATE ROLE \"{{name}}\" WITH LOGIN PASSWORD '{{password}}' VALID UNTIL '{{expiration}}'; GRANT SELECT ON ALL TABLES IN SCHEMA public TO \"{{name}}\";"

./vault write -f transit/keys/paie
```

`commandes de l'étape 3` :

```bash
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
```
