---
title: Installer Ansible
points: 20
checks:
  - name: "ansible-core 2.21.7 est installé"
    run: |-
      ansible --version | head -n 1
    expect:
      contains: "core 2.21.7"
  - name: "ansible-playbook est disponible"
    run: |-
      ansible-playbook --version | head -n 1
    expect:
      contains: "2.21.7"
hints:
  - "pipx installe chaque outil Python dans son propre environnement, dans ~/.local/bin."
  - "Si ansible est introuvable : pipx ensurepath, puis ouvre un nouveau terminal."
  - "Une autre version déjà installée ? Sans --force, pipx répond « already installed » et ne change rien."
---

On installe une version **précise** d'`ansible-core` (le moteur et les modules essentiels), avec `pipx` : chaque outil dans son propre environnement Python, sans toucher à celui du système.

```bash
sudo apt install -y pipx
pipx install --force ansible-core==2.21.7   # --force : remplace une autre version déjà installée
pipx ensurepath            # ajoute ~/.local/bin au PATH (nouveau terminal ensuite)
ansible --version
```

Crée le dossier du projet :

```bash
mkdir -p ~/memo-ansible && cd ~/memo-ansible
```

> 💡 Le paquet `ansible` d'`apt` existe, mais il est souvent en retard de plusieurs versions. Épingler la version, comme pour Terraform, garantit que toute l'équipe et la CI ont le même comportement.

Pourquoi 2.21 et pas la toute dernière ? Chaque version d'`ansible-core` exige une version minimale de Python sur la machine de contrôle : la branche 2.22 demande un Python plus récent que le 3.12 d'Ubuntu 24.04. `pipx install` le dirait avec une erreur explicite.
