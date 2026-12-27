---
title: L'agent et son modèle
points: 45
checks:
  - name: "L'agent tourne, avec ton utilisateur et pas root"
    run: |-
      [ "$(docker compose exec -T agent id -u)" = "$(id -u)" ] && echo "même utilisateur"
    expect:
      equals: "même utilisateur"
  - name: "rendu/memo.env contient les deux secrets, à jour"
    run: |-
      T=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])"); curl -s -H "X-Vault-Token: $T" http://127.0.0.1:8200/v1/secret/data/memo/config | python3 -c "import json, sys; d=json.load(sys.stdin)['data']['data']; f=open('rendu/memo.env').read().split(); print(f'MEMO_API_CLE={d[\"api_cle\"]}' in f and f'MEMO_JETON_WEBHOOK={d[\"jeton_webhook\"]}' in f)"
    expect:
      equals: "True"
  - name: "rendu/memo.env n'est lisible que par toi (600)"
    run: |-
      stat -c %a rendu/memo.env
    expect:
      equals: "600"
hints:
  - "docker compose logs agent : une erreur d'authentification (secret_id expiré ?) ou de modèle s'y affiche."
  - "UID_GID doit être dans .env, au même niveau que compose.yaml : docker compose config | grep user"
---

L'agent tournera **avec ton utilisateur**, comme l'application : il pourra lire `agent/secret_id` (600) et le fichier produit t'appartiendra.

```bash
cd ~/memo-vault
echo "UID_GID=$(id -u):$(id -g)" >> .env
mkdir -p rendu
```

La configuration de l'agent, `agent/agent.hcl` :

```hcl
vault {
  address = "http://vault:8200"
}

# S'authentifier avec AppRole, et renouveler le jeton tout seul
auto_auth {
  method "approle" {
    config = {
      role_id_file_path                   = "/agent/role_id"
      secret_id_file_path                 = "/agent/secret_id"
      remove_secret_id_file_after_reading = false
    }
  }
}

# Relire les secrets toutes les 10 secondes (5 minutes par défaut)
template_config {
  static_secret_render_interval = "10s"
}

# Le fichier de configuration de Mémo, lisible par son seul utilisateur
template {
  destination = "/rendu/memo.env"
  perms       = "0600"
  contents    = <<-EOT
  {{ with secret "secret/data/memo/config" -}}
  MEMO_API_CLE={{ .Data.data.api_cle }}
  MEMO_JETON_WEBHOOK={{ .Data.data.jeton_webhook }}
  {{ end -}}
  EOT
}
```

Le service, dans `compose.yaml` (avant `volumes:`) :

```yaml
  agent:
    image: hashicorp/vault:2.2.2
    command: ["agent", "-config=/agent/agent.hcl"]
    user: "${UID_GID:?définis UID_GID dans .env}"
    volumes:
      - ./agent:/agent:ro
      - ./rendu:/rendu
    depends_on: [vault]
    restart: unless-stopped
```

```bash
docker compose up -d agent
sleep 5
docker compose logs agent | grep -i rendered
cat rendu/memo.env
```

L'agent a lu le secret **avec le jeton de Mémo** (politique `memo`), jamais avec le jeton root.
