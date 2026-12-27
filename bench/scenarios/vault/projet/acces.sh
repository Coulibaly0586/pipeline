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
