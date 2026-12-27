# Étape 1 : le secret de la Paie et sa politique (avec le jeton root)
./vault kv put secret/paie/config cle_banque="$(openssl rand -hex 20)"
./vault policy write paie - < politiques/paie.hcl

# Avant de confier la politique : ce qu'elle permet, et ce qu'elle refuse
jeton=$(./vault token create -policy=paie -no-default-policy -ttl=5m -field=token)
./vault token capabilities "$jeton" secret/data/paie/config      # read
./vault token capabilities "$jeton" secret/data/memo/config      # deny
./vault token revoke "$jeton"
