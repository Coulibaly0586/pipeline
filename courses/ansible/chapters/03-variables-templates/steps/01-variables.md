---
title: Des variables par groupe et par serveur
points: 35
checks:
  - name: "Le groupe web définit le nom du site et le port de Mémo"
    run: |-
      ansible-inventory --host web1
    expect:
      matches: "(?s)\"memo_port\": 8080.*\"site_nom\": \"M"
  - name: "web1 garde la couleur du groupe"
    run: |-
      ansible-inventory --host web1
    expect:
      contains: "\"couleur\": \"#34b585\""
  - name: "web2 a sa propre couleur (host_vars l'emporte)"
    run: |-
      ansible-inventory --host web2
    expect:
      contains: "\"couleur\": \"#9d86d9\""
hints:
  - "Les dossiers group_vars et host_vars se placent à côté de inventaire.ini."
  - "Le nom du fichier doit être exactement celui du groupe (web.yml) ou du serveur (web2.yml)."
---

Les variables du groupe `web`, dans `group_vars/web.yml` :

```yaml
site_nom: "Mémo"
memo_port: 8080
couleur: "#34b585"
```

Et une exception pour `web2`, dans `host_vars/web2.yml` :

```yaml
couleur: "#9d86d9"
```

```bash
mkdir -p group_vars host_vars
# … crée les deux fichiers, puis :
ansible-inventory --host web1        # toutes les variables vues pour web1
ansible-inventory --host web2        # la couleur de web2 l'emporte
ansible web -m ansible.builtin.debug -a "var=couleur"
ansible web -m ansible.builtin.debug -a "var=couleur" -e "couleur=rouge"   # -e l'emporte sur tout
```
