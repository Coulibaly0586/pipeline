---
title: Faire l'inventaire du serveur
points: 30
checks:
  - name: "Le rapport contient la version du noyau"
    run: |-
      grep -qF "$(uname -r)" rapports/systeme.txt
  - name: "Le rapport contient le nom de la distribution"
    run: |-
      . /etc/os-release && grep -qF "$PRETTY_NAME" rapports/systeme.txt
  - name: "Le rapport contient le nombre de processeurs"
    run: |-
      grep -Eq "^processeurs: $(nproc)$" rapports/systeme.txt
hints:
  - "/etc/os-release est un fichier de variables : « . /etc/os-release » les charge dans ton shell."
  - "Respecte exactement le format « processeurs: 4 » (sans espace avant les deux-points)."
---

Avant d'administrer un serveur, on fait son **inventaire**. Chaque information vient d'une commande ou d'un fichier :

```bash
uname -r                        # version du noyau
cat /etc/os-release             # distribution
nproc                           # nombre de processeurs
free -h                         # mémoire
df -h /                         # espace disque
uptime                          # depuis quand la machine tourne
```

Assemble le rapport d'un coup, avec `>` (écrase) puis `>>` (ajoute) :

```bash
cd ~/serveur
. /etc/os-release
echo "distribution: $PRETTY_NAME"   > rapports/systeme.txt
echo "noyau: $(uname -r)"          >> rapports/systeme.txt
echo "processeurs: $(nproc)"       >> rapports/systeme.txt
free -h                            >> rapports/systeme.txt
df -h /                            >> rapports/systeme.txt
cat rapports/systeme.txt
```

`$(commande)` remplace la commande par son résultat : c'est la **substitution de commande**, partout dans les scripts.
