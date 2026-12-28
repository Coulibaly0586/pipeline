---
title: GitLab sur ta machine
points: 40
checks:
  - name: "GitLab 19.6.3 répond sur http://localhost:8929"
    run: |-
      curl -s http://127.0.0.1:8929/api/v4/version -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" | python3 -c "import json, sys; print(json.load(sys.stdin)['version'])"
    expect:
      contains: "19.6.3"
  - name: ".env n'est lisible que par toi (600)"
    run: |-
      stat -c %a .env
    expect:
      equals: "600"
  - name: "Le jeton d'accès de .env est valide, pour le compte root"
    run: |-
      curl -s http://127.0.0.1:8929/api/v4/user -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" | python3 -c "import json, sys; print(json.load(sys.stdin)['username'])"
    expect:
      equals: "root"
  - name: "Il a une date d'expiration, et seulement les portées api et write_repository"
    run: |-
      curl -s http://127.0.0.1:8929/api/v4/personal_access_tokens/self -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" | python3 -c "import json, sys; d=json.load(sys.stdin); print(bool(d['expires_at']), sorted(d['scopes']))"
    expect:
      equals: "True ['api', 'write_repository']"
hints:
  - "Le premier démarrage prend plusieurs minutes : docker compose logs -f gitlab, et patience jusqu'à ce que /users/sign_in réponde 200."
  - "« 502 » ou « GitLab is taking too much time to respond » : GitLab démarre encore."
  - "gitlab-rails runner est lent (une minute) : c'est normal, il charge toute l'application."
---

Le dossier du lab, et ses secrets dans `.env` (lisible par toi seul) : le mot de passe de `root`, et un jeton d'accès choisi d'avance.

```bash
mkdir -p ~/memo-gitlab && cd ~/memo-gitlab
umask 077
cat > .env <<EOF
GITLAB_ROOT_PASSWORD=$(openssl rand -hex 16)
GITLAB_TOKEN=glpat-$(openssl rand -hex 20)
EOF
umask 022
```

Le fichier `compose.yaml` : GitLab, et le runner qui exécutera les jobs.

```yaml
services:
  gitlab:
    image: gitlab/gitlab-ce:19.6.3-ce.0
    hostname: gitlab
    environment:
      GITLAB_ROOT_PASSWORD: ${GITLAB_ROOT_PASSWORD:?définis GITLAB_ROOT_PASSWORD dans .env}
      GITLAB_OMNIBUS_CONFIG: |
        external_url 'http://localhost:8929'
        registry_external_url 'http://localhost:5050'
        puma['worker_processes'] = 0
        prometheus_monitoring['enable'] = false
        gitlab_kas['enable'] = false
    ports:
      - "127.0.0.1:8929:8929"     # l'interface web, l'API et Git en HTTP
      - "127.0.0.1:5050:5050"     # le registre d'images (chapitre 5)
    volumes:
      - gitlab_config:/etc/gitlab
      - gitlab_logs:/var/log/gitlab
      - gitlab_data:/var/opt/gitlab
    shm_size: 256m
    restart: unless-stopped

  runner:
    image: gitlab/gitlab-runner:v19.6.2
    network_mode: host                               # comme ses jobs : GitLab est à localhost:8929
    volumes:
      - runner_config:/etc/gitlab-runner
      - /var/run/docker.sock:/var/run/docker.sock    # l'exécuteur Docker lance un conteneur par job
    depends_on: [gitlab]
    restart: unless-stopped

volumes:
  gitlab_config:
  gitlab_logs:
  gitlab_data:
  runner_config:
```

`puma`, `prometheus_monitoring` et `gitlab_kas` réduisent la mémoire utilisée : un seul processus web, pas de supervision interne, pas d'agent Kubernetes.

```bash
docker compose up -d
until curl -sf -o /dev/null http://127.0.0.1:8929/users/sign_in; do sleep 10; done    # plusieurs minutes
echo "GitLab est prêt"
```

Le jeton d'accès personnel de `root`, avec la valeur de `.env`, deux portées et 30 jours de validité. On passe par la console de GitLab (`gitlab-rails runner`) ; dans l'interface, c'est **Préférences → Jetons d'accès**.

```bash
docker compose exec -T -e JETON="$(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" gitlab gitlab-rails runner '
  jeton = User.find_by_username("root").personal_access_tokens.create!(
    name: "cours", scopes: [:api, :write_repository], expires_at: 30.days.from_now)
  jeton.set_token(ENV["JETON"])
  jeton.save!
  puts "jeton créé, expire le #{jeton.expires_at}"'
```

```bash
curl -s http://127.0.0.1:8929/api/v4/user -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" | python3 -m json.tool | head -n 8
```

Tu peux aussi ouvrir http://localhost:8929 et te connecter en `root`, avec le mot de passe de `.env`.
