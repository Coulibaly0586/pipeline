---
title: Installer Docker Engine depuis le dépôt officiel
points: 30
checks:
  - name: "Le daemon répond (Client ET Server)"
    run: |-
      docker version --format '{{.Server.Version}}'
    expect:
      matches: "^\\d+\\."
  - name: "L'ancien paquet docker.io de la distribution n'est pas installé"
    run: |-
      dpkg -l docker.io 2>/dev/null | grep -c '^ii'
    expect:
      equals: "0"
  - name: "Le plugin docker compose (v2) est installé"
    run: |-
      docker compose version
  - name: "Le plugin buildx est installé"
    run: |-
      docker buildx version
hints:
  - "Sur Ubuntu, remplace « debian » par « ubuntu » dans l'URL de la clé ET du dépôt : les mélanger donne une erreur GPG."
  - "Sur Red Hat, le service n'est pas démarré automatiquement : sudo systemctl enable --now docker."
---

Choisis l'onglet de ta distribution. Dans les deux cas : on retire les anciens paquets, on ajoute le dépôt officiel, puis on installe.

```bash tab="Debian / Ubuntu"
# 1. Retirer les anciens paquets en conflit
for pkg in docker.io docker-doc docker-compose podman-docker containerd runc; do
  sudo apt-get remove -y $pkg
done

# 2. Ajouter la clé GPG officielle (Ubuntu : remplacer debian par ubuntu)
sudo apt-get update
sudo apt-get install -y ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc

# 3. Ajouter le dépôt
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] \
https://download.docker.com/linux/debian $(. /etc/os-release && echo "$VERSION_CODENAME") stable" \
| sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# 4. Installer
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

```bash tab="Red Hat / Rocky / Alma"
sudo dnf remove -y docker docker-client docker-common docker-latest docker-engine podman runc
sudo dnf -y install dnf-plugins-core
sudo dnf config-manager --add-repo https://download.docker.com/linux/rhel/docker-ce.repo
sudo dnf install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo systemctl enable --now docker      # pas démarré automatiquement sur RHEL
```

Vérifie l'origine du paquet (Debian / Ubuntu) :

```bash
apt-cache policy docker-ce     # doit pointer vers download.docker.com
```
