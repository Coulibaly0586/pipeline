---
title: Générer une clé et se connecter avec
points: 40
checks:
  - name: "Une clé ed25519 existe"
    run: |-
      ssh-keygen -lf ~/.ssh/id_ed25519.pub
    expect:
      contains: "(ED25519)"
  - name: "Elle est autorisée sur ce serveur"
    run: |-
      grep -qF "$(awk '{print $2}' ~/.ssh/id_ed25519.pub)" ~/.ssh/authorized_keys
  - name: "Les droits sont stricts (700 pour ~/.ssh, 600 pour authorized_keys)"
    run: |-
      stat -c '%a' ~/.ssh ~/.ssh/authorized_keys | paste -sd' '
    expect:
      equals: "700 600"
  - name: "Une vraie connexion par clé réussit"
    run: |-
      ssh -o BatchMode=yes -o StrictHostKeyChecking=accept-new -o ConnectTimeout=5 \
        -i ~/.ssh/id_ed25519 "$(id -un)@localhost" 'echo connexion-ok'
    expect:
      equals: "connexion-ok"
hints:
  - "BatchMode=yes interdit toute question interactive : si la clé ne suffit pas, la connexion échoue au lieu de demander un mot de passe."
  - "Pour cet exercice, une clé sans phrase de passe (-N '') évite les questions ; sur ton poste, mets-en une."
  - "Serveur SSH absent ? sudo apt install -y openssh-server"
---

Pour l'exercice, le serveur et le client sont la même machine : tu te connectes à `localhost`.

```bash
sudo apt install -y openssh-server            # s'il n'est pas déjà là
ls -la ~/.ssh 2>/dev/null
ssh-keygen -t ed25519 -C "$(id -un)@serveur-memo" -f ~/.ssh/id_ed25519 -N ''
ssh-keygen -lf ~/.ssh/id_ed25519.pub          # l'empreinte de la clé
```

Autorise la clé publique, avec les bons droits :

```bash
mkdir -p ~/.ssh && chmod 700 ~/.ssh
cat ~/.ssh/id_ed25519.pub >> ~/.ssh/authorized_keys
chmod 600 ~/.ssh/authorized_keys
ssh -i ~/.ssh/id_ed25519 localhost 'hostname; whoami'
```

Depuis ton vrai poste, c'est `ssh-copy-id utilisateur@serveur` qui fait tout cela en une commande.
