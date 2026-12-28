---
title: Le projet Mémo et son runner
points: 40
checks:
  - name: "Le projet root/memo existe, et sa branche main a des commits"
    run: |-
      curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/repository/commits?ref_name=main" -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" | python3 -c "import json, sys; print(len(json.load(sys.stdin)) > 0)"
    expect:
      equals: "True"
  - name: "Le dépôt local pousse vers GitLab, sans jeton dans sa configuration"
    run: |-
      echo "$(git -C memo remote get-url origin) $(grep -c glpat memo/.git/config)"
    expect:
      equals: "http://localhost:8929/root/memo.git 0"
  - name: "Un runner est en ligne"
    run: |-
      curl -s "http://127.0.0.1:8929/api/v4/runners/all?status=online" -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" | python3 -c "import json, sys; print(len(json.load(sys.stdin)) > 0)"
    expect:
      equals: "True"
  - name: "Il utilise l'exécuteur Docker, avec le réseau de l'hôte"
    run: |-
      docker compose exec -T runner grep -cE 'executor = "docker"|network_mode = "host"' /etc/gitlab-runner/config.toml
    expect:
      equals: "2"
hints:
  - "La configuration du runner est dans son volume : docker compose exec runner cat /etc/gitlab-runner/config.toml"
  - "Un push refusé en 401 : l'aide aux identifiants doit lire GITLAB_TOKEN dans ~/memo-gitlab/.env."
---

Mémo, celui du cours GitHub Actions (code, tests, linter, Dockerfile), dans le dossier `memo/`, un dépôt Git :

```bash
cd ~/memo-gitlab
git clone --depth 1 --filter=blob:none --sparse https://github.com/Coulibaly0586/pipeline.git /tmp/pipeline
git -C /tmp/pipeline sparse-checkout set projets/cicd-memo
cp -r /tmp/pipeline/projets/cicd-memo memo && rm -rf /tmp/pipeline
cd memo
git init -b main
git add . && git commit -m "Mémo : code, tests et Dockerfile"
```

Le projet, créé par l'API :

```bash
cd ~/memo-gitlab
curl -s -X POST http://127.0.0.1:8929/api/v4/projects -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" \
  --data "name=memo&visibility=private" | python3 -c "import json, sys; print(json.load(sys.stdin)['web_url'])"
```

Le push, en HTTP. Le jeton n'apparaît **pas** dans l'URL : une aide aux identifiants le lit dans `.env` au moment du push.

```bash
cd ~/memo-gitlab/memo
git remote add origin http://localhost:8929/root/memo.git
git config credential.helper '!f() { echo username=root; echo "password=$(grep ^GITLAB_TOKEN= ~/memo-gitlab/.env | cut -d= -f2-)"; }; f'
git push -u origin main
```

Le runner : on le **crée** dans GitLab (ce qui donne son jeton `glrt-…`), puis on l'**enregistre** dans le conteneur `runner`, avec l'exécuteur Docker et le réseau de l'hôte pour les jobs.

```bash
cd ~/memo-gitlab
jeton_runner=$(curl -s -X POST http://127.0.0.1:8929/api/v4/user/runners -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" \
  --data "runner_type=instance_type&description=runner-du-lab&run_untagged=true" | python3 -c "import json, sys; print(json.load(sys.stdin)['token'])")
docker compose exec -T runner gitlab-runner register --non-interactive \
  --url http://localhost:8929 --token "$jeton_runner" \
  --executor docker --docker-image python:3.13-slim --docker-network-mode host
docker compose exec runner gitlab-runner list
```

Le runner et ses jobs utilisent le **réseau de l'hôte** : pour eux, GitLab est `http://localhost:8929`, comme pour toi. C'est important pour le clone, mais aussi pour l'envoi des artefacts et des rapports (chapitre 3), fait par un conteneur auxiliaire du runner. Dans l'interface : **Admin → CI/CD → Runners**, le runner est en ligne.
