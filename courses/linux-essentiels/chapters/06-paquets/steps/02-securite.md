---
title: Activer les mises à jour de sécurité automatiques
points: 40
checks:
  - name: "unattended-upgrades est installé"
    run: |-
      dpkg-query -W -f='${Status}' unattended-upgrades
    expect:
      equals: "install ok installed"
  - name: "Les mises à jour automatiques sont activées"
    run: |-
      apt-config dump | grep -E '^APT::Periodic::Unattended-Upgrade '
    expect:
      contains: '"1"'
  - name: "ShellCheck est installé (pour le chapitre 10)"
    run: |-
      shellcheck --version
    expect:
      contains: "ShellCheck"
hints:
  - "apt-config dump affiche la configuration effective d'apt, tous fichiers confondus."
---

```bash
sudo apt install -y unattended-upgrades shellcheck
sudo dpkg-reconfigure -f noninteractive unattended-upgrades    # crée /etc/apt/apt.conf.d/20auto-upgrades
cat /etc/apt/apt.conf.d/20auto-upgrades
apt-config dump | grep Periodic
```

Le fichier `20auto-upgrades` doit contenir :

```
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
```

Teste une simulation (rien n'est installé) :

```bash
sudo unattended-upgrade --dry-run --debug 2>&1 | tail -5
```

> 💡 Les mises à jour automatiques ne concernent que la **sécurité** par défaut : une montée de version qui casse tout reste ta décision.
