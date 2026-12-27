---
title: Vault en mode serveur
points: 40
checks:
  - name: "Vault répond sur 127.0.0.1:8200, avec le stockage raft"
    run: |-
      curl -s http://127.0.0.1:8200/v1/sys/seal-status | python3 -c "import json, sys; d=json.load(sys.stdin); print(d['storage_type'], d['version'])"
    expect:
      equals: "raft 2.2.2"
  - name: "Les données de Vault sont dans un volume"
    run: |-
      docker compose config --format json | python3 -c "import json, sys; v=json.load(sys.stdin)['services']['vault']['volumes']; print([x['target'] for x in v if x['type'] == 'volume'])"
    expect:
      contains: "/vault/file"
  - name: "Le port de Vault n'est ouvert que sur la machine (127.0.0.1)"
    run: |-
      docker compose port vault 8200
    expect:
      equals: "127.0.0.1:8200"
  - name: "./vault lance le CLI de Vault dans le conteneur"
    run: |-
      ./vault version
    expect:
      contains: "Vault v2.2.2"
hints:
  - "docker compose logs vault : une erreur de config.hcl s'y affiche au démarrage."
  - "Le dossier de configuration s'appelle config/ : un dossier vault/ entrerait en conflit avec le script ./vault."
---

Le dossier de travail, et la configuration du serveur, `config/vault.hcl` :

```bash
mkdir -p ~/memo-vault/config && cd ~/memo-vault
```

```hcl
ui            = true
disable_mlock = true          # recommandé avec le stockage raft
api_addr      = "http://vault:8200"
cluster_addr  = "http://vault:8201"

storage "raft" {
  path    = "/vault/file"
  node_id = "vault-1"
}

listener "tcp" {
  address     = "0.0.0.0:8200"
  tls_disable = true          # lab seulement : en production, toujours du TLS
}
```

Le fichier `compose.yaml` :

```yaml
services:
  vault:
    image: hashicorp/vault:2.2.2
    command: ["server", "-config=/etc/vault/config.hcl"]
    environment:
      VAULT_ADDR: http://127.0.0.1:8200     # pour le CLI, dans le conteneur
    volumes:
      - ./config/vault.hcl:/etc/vault/config.hcl:ro
      - vault_data:/vault/file
      - vault_logs:/vault/logs
    ports:
      - "127.0.0.1:8200:8200"
    restart: unless-stopped

volumes:
  vault_data:
  vault_logs:
```

Pour ne pas installer le CLI de Vault sur ta machine, un petit script `vault` le lance dans le conteneur. Il transmet ton jeton (`VAULT_TOKEN`) s'il est défini :

```bash
cat > vault <<'EOF'
#!/usr/bin/env bash
# Le CLI de Vault, dans le conteneur, avec le jeton de la session (VAULT_TOKEN)
exec docker compose exec -T -e VAULT_TOKEN vault vault "$@"
EOF
chmod +x vault
```

```bash
docker compose up -d
./vault version
./vault status          # Initialized false, Sealed true : normal
```

`./vault status` répond avec un code de sortie 2 tant que le coffre est scellé : ce n'est pas une erreur du script.
