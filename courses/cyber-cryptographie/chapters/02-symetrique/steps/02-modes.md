---
title: Deux mauvais choix, vus de près
points: 40
checks:
  - name: "symetrique/constat.txt donne le nombre de blocs différents en ECB et en CTR"
    run: |-
      d() { od -An -v -tx1 -w16 "$1" | sort -u | wc -l | xargs; }; [ "$(xargs < symetrique/constat.txt)" = "ecb: $(d symetrique/gardes.ecb) ctr: $(d symetrique/gardes.ctr)" ] && echo juste || echo "à recompter"
    expect:
      equals: "juste"
  - name: "En ECB, le planning chiffré laisse voir ses répétitions"
    run: |-
      od -An -v -tx1 -w16 symetrique/gardes.ecb | sort -u | wc -l | awk '{print ($1 < 10) ? "visible" : "caché"}'
    expect:
      equals: "visible"
  - name: "La dose chiffrée en CTR a été falsifiée sans la clé : elle se déchiffre en 8500 mg"
    run: |-
      ./labo sh -c 'openssl enc -d -aes-256-ctr -K "$(cat cles/demo.hex)" -iv "$(cat cles/demo-iv.hex)" -in symetrique/perfusion-falsifiee.ctr'
    expect:
      equals: "patient=P0118;dose=8500;unite=mg"
  - name: "falsifier.py n'utilise aucune clé"
    run: |-
      grep -cE 'cles/|\.key|demo' falsifier.py
    expect:
      equals: "0"
hints:
  - "Compter les blocs différents : od -An -v -tx1 -w16 FICHIER | sort -u | wc -l"
  - "constat.txt contient deux lignes : « ecb: N » puis « ctr: N »."
  - "XOR s'annule : chiffré ^ ancien donne le flux de clé, et flux ^ nouveau donne le nouveau chiffré. En une ligne : chiffre[position + i] ^= ancien[i] ^ nouveau[i]"
---

**Premier mauvais choix : ECB.** `donnees/gardes.txt` est le planning des gardes, 200 lignes très régulières. Chiffre-le de deux façons, avec la même clé :

```bash
cd ~/crypto-akwaba && mkdir -p symetrique
./labo openssl rand -hex 32 > cles/demo.hex
./labo openssl rand -hex 16 > cles/demo-iv.hex
./labo sh -c 'openssl enc -aes-256-ecb -K "$(cat cles/demo.hex)" -in donnees/gardes.txt -out symetrique/gardes.ecb
openssl enc -aes-256-ctr -K "$(cat cles/demo.hex)" -iv "$(cat cles/demo-iv.hex)" -in donnees/gardes.txt -out symetrique/gardes.ctr'
od -An -v -tx1 -w16 symetrique/gardes.ecb | sort | uniq -c | sort -rn | head
```

Un espion ne lit pas les mots, mais il voit que le planning n'est fait que d'une poignée de blocs, lesquels reviennent, et dans quel ordre. S'il connaît **une** ligne, il les lit presque toutes.

**À toi** : compte les blocs **différents** dans chaque fichier, et note-les dans `symetrique/constat.txt`, sous la forme `ecb: N` puis `ctr: N`, une par ligne.

**Second mauvais choix : chiffrer sans authentifier.** CTR cache bien les répétitions. Voici une prescription de perfusion, chiffrée en CTR :

```bash
cd ~/crypto-akwaba
cat donnees/perfusion.txt
./labo sh -c 'openssl enc -aes-256-ctr -K "$(cat cles/demo.hex)" -iv "$(cat cles/demo-iv.hex)" -in donnees/perfusion.txt -out symetrique/perfusion.ctr'
```

Tu es l'attaquant : tu n'as **pas** la clé, mais tu connais le format du message, et tu devines la dose. Complète `falsifier.py` :

```python
"""Change une valeur dans un fichier chiffré en AES-CTR, sans connaître la clé."""
from pathlib import Path

chiffre = bytearray(Path("symetrique/perfusion.ctr").read_bytes())
position = "patient=P0118;dose=0850;unite=mg".index("0850")      # le format du message est connu
ancien, nouveau = b"0850", b"8500"
for i in range(4):
    # à toi : modifie l'octet position + i : XOR avec l'ancien caractère, puis avec le nouveau
Path("symetrique/perfusion-falsifiee.ctr").write_bytes(chiffre)
```

```bash
cd ~/crypto-akwaba
./labo python falsifier.py
./labo sh -c 'openssl enc -d -aes-256-ctr -K "$(cat cles/demo.hex)" -iv "$(cat cles/demo-iv.hex)" -in symetrique/perfusion-falsifiee.ctr'
```

Dix fois la dose, sans aucune erreur au déchiffrement. Avec le coffre de l'étape précédente, le même geste aurait été refusé. Retiens-le : **chiffré ne veut pas dire protégé contre la modification**.
