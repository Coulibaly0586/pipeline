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
