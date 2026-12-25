---
title: Installer nginx et l'inspecter
points: 40
checks:
  - name: "nginx est installé"
    run: |-
      dpkg-query -W -f='${Status}' nginx
    expect:
      equals: "install ok installed"
  - name: "Il fait partie des paquets installés à la main"
    run: |-
      apt-mark showmanual | grep -cx nginx
    expect:
      equals: "1"
  - name: "Le service nginx tourne"
    run: |-
      systemctl is-active nginx
    expect:
      equals: "active"
  - name: "rapports/nginx-fichiers.txt liste les fichiers du paquet"
    run: |-
      grep -c "^/etc/nginx" rapports/nginx-fichiers.txt
    expect:
      gt: 3
hints:
  - "dpkg -L liste les fichiers d'un paquet installé ; dpkg -S fait l'inverse (à quel paquet appartient un fichier)."
---

nginx sera le **reverse proxy** de Mémo au chapitre 9 :

```bash
sudo apt update
sudo apt install -y nginx
sudo systemctl enable --now nginx            # déjà fait sur Ubuntu ; indispensable sur d'autres systèmes
apt show nginx 2>/dev/null | head -12
systemctl status nginx --no-pager
curl -sI http://localhost | head -3          # la page d'accueil par défaut
```

Où sont passés ses fichiers ?

```bash
dpkg -L nginx-common | head -20
dpkg -L nginx nginx-common > ~/serveur/rapports/nginx-fichiers.txt
dpkg -S /usr/sbin/nginx                      # quel paquet a installé ce fichier ?
```
