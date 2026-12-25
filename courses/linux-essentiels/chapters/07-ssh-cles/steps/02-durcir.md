---
title: Durcir sshd sans se fermer la porte
points: 40
checks:
  - name: "Le fichier de durcissement désactive mots de passe et connexion root"
    run: |-
      grep -Eic '^(PasswordAuthentication no|KbdInteractiveAuthentication no|PermitRootLogin no)$' /etc/ssh/sshd_config.d/10-durcissement.conf
    expect:
      equals: "3"
  - name: "Le serveur ne propose plus que les clés (vu de l'extérieur)"
    run: |-
      ssh -o BatchMode=yes -o PubkeyAuthentication=no -o PreferredAuthentications=password,keyboard-interactive \
        -o StrictHostKeyChecking=accept-new -o ConnectTimeout=5 localhost true 2>&1
    expect:
      contains: "Permission denied (publickey)"
  - name: "La connexion par clé fonctionne toujours"
    run: |-
      ssh -o BatchMode=yes -o ConnectTimeout=5 -i ~/.ssh/id_ed25519 localhost 'echo toujours-ok'
    expect:
      equals: "toujours-ok"
hints:
  - "« Permission denied (publickey) » : le serveur annonce qu'il n'accepte QUE les clés. C'est le résultat attendu."
  - "Si une option ne prend pas effet, un fichier plus tôt dans l'ordre alphabétique la fixe déjà : sudo sshd -T | grep -i password"
---

**1. Garde une session ouverte.** Ouvre un second terminal connecté au serveur, et ne le ferme pas avant la fin.

**2. Écris le durcissement** dans `/etc/ssh/sshd_config.d/10-durcissement.conf` :

```
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
```

```bash
sudo nano /etc/ssh/sshd_config.d/10-durcissement.conf
ls /etc/ssh/sshd_config.d/                     # 10-durcissement.conf passe avant 50-cloud-init.conf
```

**3. Teste, puis recharge :**

```bash
sudo sshd -t && echo "configuration valide"
sudo systemctl reload ssh                      # « sshd » sur Rocky / Alma
sudo sshd -T | grep -Ei '^(passwordauthentication|permitrootlogin|kbdinteractiveauthentication) '
```

**4. Vérifie dans le second terminal** qu'une nouvelle connexion par clé fonctionne : `ssh localhost true && echo ok`.
