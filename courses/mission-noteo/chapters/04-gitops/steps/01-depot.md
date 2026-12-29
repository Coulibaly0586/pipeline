---
title: Le dépôt sur le serveur Git interne
points: 40
checks:
  - name: "Le serveur Git interne tourne (noteo-git), dans le réseau du cluster"
    run: |-
      docker inspect -f '{{.State.Running}} {{range $n, $c := .NetworkSettings.Networks}}{{$n}}{{end}}' noteo-git
    expect:
      equals: "true kind"
  - name: "La branche main du serveur est celle du dépôt local"
    run: |-
      [ "$(git -C depot ls-remote origin refs/heads/main | cut -f1)" = "$(git -C depot rev-parse HEAD)" ] && echo "à jour"
    expect:
      equals: "à jour"
  - name: "Le dépôt contient le chart, et pas la clé privée du serveur Git"
    run: |-
      git -C depot ls-tree -r --name-only HEAD | grep -cE '^charts/memo/Chart.yaml$|(^|/)cle$'
    expect:
      equals: "1"
hints:
  - "La clé privée reste hors du dépôt : elle est dans ~/noteo/outils, pas dans ~/noteo/depot."
  - "Le serveur met quelques secondes à accepter SSH après son démarrage : git ls-remote origin, et réessaie."
---

L'équipe plateforme te fournit son serveur Git interne. Lance-le avec son outillage (une clé SSH dédiée, et le serveur, dans le réseau du cluster) :

```bash
cd ~/noteo && mkdir -p outils
ssh-keygen -t ed25519 -f outils/cle -N "" -C "noteo@plateforme"
cat > outils/Dockerfile <<'EOF'
# Le serveur Git interne de Notéo, en SSH : seul git est permis (git-shell)
FROM alpine:3.22
RUN apk add --no-cache openssh git \
 && adduser -D -s /usr/bin/git-shell git \
 && echo "git:*" | chpasswd -e \
 && ssh-keygen -A \
 && install -d -o git -g git -m 700 /home/git/.ssh \
 && git init --bare -b main /srv/git/noteo.git \
 && chown -R git:git /srv/git
COPY --chown=git:git --chmod=600 cle.pub /home/git/.ssh/authorized_keys
EXPOSE 22
CMD ["/usr/sbin/sshd", "-D", "-e"]
EOF
docker build -t noteo-git outils/
docker run -d --name noteo-git --network kind -p 127.0.0.1:2223:22 --restart unless-stopped noteo-git
```

Le dépôt de l'équipe, c'est `~/noteo/depot` (il contient déjà le chart). Fais-en un dépôt Git, relié au serveur :

- adresse du serveur, depuis ta machine : `ssh://git@127.0.0.1:2223/srv/git/noteo.git` ;
- la clé : `outils/cle` (par exemple avec `git config core.sshCommand "ssh -i …"`) ;
- branche `main`, un premier commit avec le chart, puis le push.

```bash
git -C ~/noteo/depot ls-remote origin
```
