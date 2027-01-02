---
title: Un sceau que l'attaquant ne peut pas refaire
points: 50
checks:
  - name: "La clé du sceau fait 32 octets, tirés au hasard"
    run: |-
      wc -c < cles/sceau.key | xargs
    expect:
      equals: "32"
  - name: "scelles.txt scelle les 12 ordonnances, et elles sont intactes"
    run: |-
      echo "$(wc -l < scelles.txt | xargs) $(./labo python sceller.py verifier donnees/ordonnances scelles.txt)"
    expect:
      equals: "12 intact"
  - name: "Le sceau dépend de la clé : ce n'est pas un simple SHA-256"
    run: |-
      ./labo python -c "
      import hashlib, hmac
      from pathlib import Path
      f = Path('donnees/ordonnances/ord-001.txt'); m = f.name.encode() + b'\\0' + f.read_bytes()
      print(hmac.new(Path('cles/sceau.key').read_bytes(), m, hashlib.sha256).hexdigest() in Path('scelles.txt').read_text())"
    expect:
      equals: "True"
  - name: "Une dose modifiée, deux fichiers échangés, un fichier supprimé : tout est détecté"
    run: |-
      t=$(mktemp -d -p .); trap 'rm -rf "$t"' EXIT
      o=donnees/ordonnances; mkdir "$t/a" "$t/b" "$t/c"; for d in a b c; do cp $o/*.txt "$t/$d/"; done
      echo x >> "$t/a/ord-003.txt"; cp $o/ord-001.txt "$t/b/ord-002.txt"; cp $o/ord-002.txt "$t/b/ord-001.txt"; rm "$t/c/ord-005.txt"
      ./labo sh -c "for d in a b c; do python sceller.py verifier $t/\$d scelles.txt; done" | tr '\n' ' ' | xargs
    expect:
      equals: "ALTÉRÉ : ord-003.txt ALTÉRÉ : ord-001.txt, ord-002.txt ALTÉRÉ : ord-005.txt"
hints:
  - "hmac.new(clé, message, hashlib.sha256).hexdigest() rend le sceau en texte."
  - "La vérification : if f.name in attendus and not hmac.compare_digest(sceau(f), attendus[f.name]): faux.append(f.name)"
---

Au cours précédent, l'empreinte d'une ordonnance trahissait la falsification. Mais un attaquant qui écrit dans le dossier peut aussi réécrire le fichier d'empreintes. Ajoute une clé, tirée au hasard :

```bash
cd ~/crypto-akwaba && mkdir -p cles
./labo openssl rand -out cles/sceau.key 32
chmod 600 cles/sceau.key
```

Complète `sceller.py` :

```python
"""Scelle un dossier : une empreinte avec clé (HMAC) par fichier.

    ./labo python sceller.py creer    DOSSIER SCELLES.txt
    ./labo python sceller.py verifier DOSSIER SCELLES.txt
"""
import hashlib
import hmac
import sys
from pathlib import Path

CLE = Path("cles/sceau.key").read_bytes()


def sceau(fichier: Path) -> str:
    message = fichier.name.encode() + b"\0" + fichier.read_bytes()
    # à toi : rends le HMAC-SHA-256 de message avec CLE, en hexadécimal


action, dossier, scelles = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
fichiers = sorted(dossier.glob("*.txt"))
if action == "creer":
    scelles.write_text("".join(f"{sceau(f)}  {f.name}\n" for f in fichiers))
    print(len(fichiers), "fichiers scellés")
else:
    attendus = {nom: s for s, nom in (ligne.split() for ligne in scelles.read_text().splitlines())}
    faux = sorted(set(attendus) ^ {f.name for f in fichiers})       # un fichier ajouté ou supprimé
    for f in fichiers:
        # à toi : si le sceau de f n'est pas celui attendu (compare avec hmac.compare_digest), ajoute f.name à faux
    print("intact" if not faux else "ALTÉRÉ : " + ", ".join(sorted(faux)))
    sys.exit(1 if faux else 0)
```

**À toi** : remplace les lignes « à toi », puis scelle et vérifie.

```bash
cd ~/crypto-akwaba
./labo python sceller.py creer donnees/ordonnances scelles.txt
./labo python sceller.py verifier donnees/ordonnances scelles.txt
```

Essaie de tricher : copie le dossier, change une dose, et vérifie la copie.

Deux détails qui comptent :

- **le nom du fichier** est scellé avec son contenu : sinon, on pourrait échanger les ordonnances de deux patients sans rien casser ;
- **`hmac.compare_digest`** met toujours le même temps, que la différence soit au début ou à la fin. Une comparaison ordinaire s'arrête au premier caractère faux, et ce temps, mesuré des milliers de fois, peut renseigner un attaquant.

> Le sceau vaut ce que vaut la clé. Ici elle est à côté des fichiers : pratique pour apprendre, inutile contre quelqu'un qui a pris la machine. En production, la vérification se fait ailleurs, ou la clé est dans un coffre (cours **Vault**).
