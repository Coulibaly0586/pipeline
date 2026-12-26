---
title: Un serveur Git, et le dépôt de Mémo dessus
points: 25
checks:
  - name: "Le serveur Git tourne sur le réseau de kind"
    run: |-
      docker inspect -f '{{.State.Running}} {{range $k, $v := .NetworkSettings.Networks}}{{$k}} {{end}}' depot-git
    expect:
      matches: "^true .*\\bkind\\b"
  - name: "Le dépôt distant a reçu le chart"
    run: |-
      git ls-remote origin main | cut -c1-40
    expect:
      matches: "^[0-9a-f]{40}$"
  - name: "La clé privée du serveur Git n'est pas versionnée"
    run: |-
      git check-ignore -q depot-git/cle && echo ignorée
    expect:
      equals: "ignorée"
hints:
  - "Le dépôt nu s'appelle /srv/git/memo.git sur le serveur ; l'utilisateur SSH est git."
  - "GIT_SSH_COMMAND donne à git la clé et les options SSH à utiliser pour ce dépôt."
---

Le serveur Git : un conteneur avec OpenSSH, un utilisateur `git` limité à `git-shell`, et un dépôt nu. Crée une paire de clés, puis `depot-git/Dockerfile` :

```bash
cd ~/memo-gitops
mkdir -p depot-git
ssh-keygen -t ed25519 -f depot-git/cle -N "" -C "gitops@memo"
```

```dockerfile
# Un serveur Git en SSH, comme GitHub en miniature : seul git est permis (git-shell)
FROM alpine:3.22
RUN apk add --no-cache openssh git \
 && adduser -D -s /usr/bin/git-shell git \
 && echo "git:*" | chpasswd -e \
 && ssh-keygen -A \
 && install -d -o git -g git -m 700 /home/git/.ssh \
 && git init --bare -b main /srv/git/memo.git \
 && chown -R git:git /srv/git
COPY --chown=git:git --chmod=600 cle.pub /home/git/.ssh/authorized_keys
EXPOSE 22
CMD ["/usr/sbin/sshd", "-D", "-e"]
```

Démarre-le sur le réseau `kind` (Argo CD le joindra par son nom, `depot-git`) et publie son SSH sur le port 2222 de la VM :

```bash
docker build -t depot-git depot-git/
docker run -d --name depot-git --network kind -p 2222:22 --restart unless-stopped depot-git
```

`~/memo-gitops` devient un dépôt Git, poussé sur ce serveur :

```bash
cat > .gitignore <<'EOF'
depot-git/cle
EOF
git init -b main
git config core.sshCommand "ssh -i $PWD/depot-git/cle -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null"
git remote add origin ssh://git@127.0.0.1:2222/srv/git/memo.git
git add . && git commit -m "Mémo : le code, le chart Helm et ses valeurs"
git push -u origin main
```
