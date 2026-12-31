---
title: Les actions, et le vérificateur
points: 50
checks:
  - name: "Au moins 3 actions, chacune avec un porteur et une échéance"
    run: |-
      sed -n '/^## Actions$/,/^## /p' livrables/post-mortem.md | grep -cE '^- .+\(porteur : [^,)]+, échéance : [^)]+\)$'
    expect:
      gt: 2
  - name: "Sans reproche : aucune recherche de coupable"
    run: |-
      grep -ciE 'faute|coupable|incompéten|négligen|aurai(t|ent) dû' livrables/post-mortem.md
    expect:
      equals: "0"
  - name: "Le vérificateur, sur ce bucket : code d'erreur, le dump tronqué et le segment manquant"
    run: |-
      d=$(ls hors-site/quotidien/ardoise-*.dump | sort | tail -n 1 | xargs basename); s=$(cd hors-site && sha256sum -c SHA256SUMS 2> /dev/null | grep -v ': OK$' | grep -oE '[0-9A-F]{24}' | head -n 1); r=0; sortie=$(./outils/verifier-sauvegardes.sh hors-site 2>&1) || r=$?; echo "code=$([ "$r" -ne 0 ] && echo erreur || echo 0) dump=$(grep -c "$d" <<< "$sortie") wal=$(grep -c "${s:-introuvable}" <<< "$sortie")"
    expect:
      matches: '^code=erreur dump=[1-9][0-9]* wal=[1-9][0-9]*$'
hints:
  - "Format d'une action : - Relire chaque nuit les dumps et vérifier la continuité des WAL (porteur : Karim, échéance : 15 janvier)"
  - "Le vérificateur continue après le premier problème : on veut la liste complète, puis un code de sortie non nul s'il y en a eu au moins un."
  - "Continuité des WAL : convertis les 16 derniers caractères du nom en nombre ($(( 16#… ))), et cherche les numéros qui ne se suivent pas."
---

Termine le post-mortem avec `## Actions` : au moins trois actions **vérifiables**, chacune sous la forme :

```text
- Ce qu'on fait (porteur : qui, échéance : quand)
```

Puis écris la première : `outils/verifier-sauvegardes.sh <dossier>`, le contrôle qui aurait donné l'alerte la nuit du disque plein. Il vérifie le bucket **sans rien y modifier**, signale **tous** les problèmes (pas seulement le premier), et sort avec un code non nul s'il en a trouvé :

1. les sommes de contrôle (`sha256sum -c`) ;
2. chaque dump, **relu en entier** avec la bonne version de PostgreSQL ;
3. la continuité des archives WAL : aucun segment ne manque entre le premier et le dernier.

```bash
cd ~/ardoise
mkdir -p outils
# … écris outils/verifier-sauvegardes.sh …
chmod +x outils/verifier-sauvegardes.sh
./outils/verifier-sauvegardes.sh hors-site; echo "code de sortie : $?"
```

Sur ce bucket, il doit nommer le dump tronqué et le segment manquant, et finir en erreur. Relis enfin tout le post-mortem à la place de Julien : te sentirais-tu accusé ?

✔️ **Fin de la mission.** Une fois les cinq jalons validés, elle s'ajoute à ton profil.
