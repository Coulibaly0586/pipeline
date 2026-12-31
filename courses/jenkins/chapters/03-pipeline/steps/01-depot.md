---
title: Le dépôt et son Jenkinsfile
points: 30
checks:
  - name: "Le serveur Git interne a reçu Mémo, avec son Jenkinsfile"
    run: |-
      docker compose exec -T git git -C /srv/git/memo.git show main:Jenkinsfile 2> /dev/null | grep -c "label 'python'"
    expect:
      equals: "1"
  - name: "Le Jenkinsfile est déclaratif, avec un délai maximum et le rapport de tests"
    run: |-
      f=memo/Jenkinsfile; echo "$(grep -c '^pipeline {' $f) $(grep -c 'timeout(' $f) $(grep -c 'junit ' $f)"
    expect:
      equals: "1 1 1"
  - name: "Le dépôt local est à jour avec le serveur"
    run: |-
      [ "$(git -C memo rev-parse HEAD)" = "$(docker compose exec -T git git -C /srv/git/memo.git rev-parse main)" ] && echo "à jour"
    expect:
      equals: "à jour"
hints:
  - "Le serveur accepte les push en git:// : git -C memo push git://127.0.0.1:9418/memo.git main"
  - "Le dépôt nu est créé au démarrage du service git : docker compose logs git si le push échoue."
---

Ajoute le serveur Git interne de l'équipe à `compose.yaml`, puis pousse Mémo avec son `Jenkinsfile` :

```dockerfile
# git/Dockerfile : un serveur Git minimal (git daemon), en accès libre sur le réseau interne
FROM alpine:3.22
RUN apk add --no-cache git git-daemon
CMD ["sh", "-c", "[ -d /srv/git/memo.git ] || git init -q --bare -b main /srv/git/memo.git; exec git daemon --reuseaddr --base-path=/srv/git --export-all --enable=receive-pack /srv/git"]
```

```yaml
# compose.yaml : le service git (et son volume depot dans volumes:)
  git:
    build: ./git
    volumes:
      - depot:/srv/git
    ports:
      - "127.0.0.1:9418:9418"
    restart: unless-stopped
```

> ⚠️ `git daemon` sans authentification, avec écriture : uniquement sur un réseau de laboratoire. En entreprise, c'est le GitLab ou le GitHub de l'équipe.

```bash
cd ~/memo-jenkins
mkdir -p git && docker compose up -d --build git
git clone --depth 1 --filter=blob:none --sparse https://github.com/Coulibaly0586/pipeline.git /tmp/pipeline
git -C /tmp/pipeline sparse-checkout set projets/cicd-memo
cp -r /tmp/pipeline/projets/cicd-memo memo && rm -rf /tmp/pipeline
# … écris memo/Jenkinsfile (celui de la théorie), puis :
cd memo && git init -q -b main && git add . && git commit -qm "Mémo et son Jenkinsfile"
git push git://127.0.0.1:9418/memo.git main
```
