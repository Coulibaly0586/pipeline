---
title: Configurer ufw
points: 50
checks:
  - name: "ufw est activé"
    run: |-
      grep -x 'ENABLED=yes' /etc/ufw/ufw.conf
    expect:
      equals: "ENABLED=yes"
  - name: "Tout est refusé en entrée par défaut"
    run: |-
      grep -E '^Default:' rapports/pare-feu.txt
    expect:
      contains: "deny (incoming)"
  - name: "SSH est ouvert"
    run: |-
      grep -cE '^(OpenSSH|22/tcp)\b.*ALLOW IN' rapports/pare-feu.txt
    expect:
      gt: 0
  - name: "HTTP est ouvert"
    run: |-
      grep -cE '^80/tcp\b.*ALLOW IN' rapports/pare-feu.txt
    expect:
      gt: 0
  - name: "Le port 8080 de Mémo n'est PAS ouvert"
    run: |-
      grep -c '8080' rapports/pare-feu.txt
    expect:
      equals: "0"
hints:
  - "La commande status a besoin de root : sudo devant ufw, et LANG=C pour une sortie en anglais, identique chez tout le monde."
  - "Si ufw n'est pas installé : sudo apt install -y ufw"
---

```bash
sudo apt install -y ufw
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow OpenSSH            # AVANT enable !
sudo ufw allow 80/tcp
sudo ufw --force enable           # --force : ne pas demander de confirmation
sudo LANG=C ufw status verbose | tee ~/serveur/rapports/pare-feu.txt
```

Une règle se supprime par son numéro :

```bash
sudo ufw status numbered
# sudo ufw delete 3
```
