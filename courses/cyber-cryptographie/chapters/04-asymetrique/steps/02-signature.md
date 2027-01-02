---
title: L'ordonnance signée
points: 40
checks:
  - name: "Les 12 ordonnances portent une signature Ed25519 valable"
    run: |-
      ./labo sh verifier-signatures.sh donnees/ordonnances
    expect:
      equals: "toutes valides"
  - name: "Une signature fait 64 octets"
    run: |-
      wc -c donnees/ordonnances/*.sig | awk '$2 != "total" {print $1}' | sort -u | xargs
    expect:
      equals: "64"
  - name: "verifier-signatures.sh refuse une ordonnance modifiée, une signature absente, et ne se sert pas de la clé privée"
    run: |-
      t=$(mktemp -d -p .); trap 'rm -rf "$t"' EXIT
      cp donnees/ordonnances/* "$t/"; echo "Dose : x10" >> "$t/ord-004.txt"; rm "$t/ord-009.txt.sig"
      ./labo sh verifier-signatures.sh "$t" | grep -oE 'ord-[0-9]+' | sort -u | xargs; grep -c 'medecin.key' verifier-signatures.sh
    expect:
      matches: "^ord-004 ord-009\\s+0$"
hints:
  - "Vérifier un fichier : openssl pkeyutl -verify -rawin -pubin -inkey cles/medecin.pub -in FICHIER -sigfile FICHIER.sig"
  - "La commande rend 0 si la signature est bonne. Dans le script : if ! openssl … > /dev/null 2>&1; then echo \"REFUSÉE : $f\"; fi"
  - "Le script est lancé par sh dans l'atelier, et reçoit le dossier en premier argument : for f in \"$1\"/*.txt"
---

Le sceau HMAC du chapitre 1 demandait la même clé des deux côtés : la pharmacie qui vérifie pourrait aussi falsifier. Avec une signature, elle peut **vérifier sans pouvoir signer**.

Le médecin crée sa paire, et signe :

```bash
cd ~/crypto-akwaba
./labo openssl genpkey -algorithm Ed25519 -out cles/medecin.key
./labo openssl pkey -in cles/medecin.key -pubout -out cles/medecin.pub
chmod 600 cles/medecin.key
./labo sh -c 'for f in donnees/ordonnances/*.txt; do openssl pkeyutl -sign -rawin -inkey cles/medecin.key -in "$f" -out "$f.sig"; done'
ls -l donnees/ordonnances | head -n 5
```

**À toi**, côté pharmacie : écris `verifier-signatures.sh`, qui reçoit un dossier, vérifie **chaque** ordonnance avec la seule clé publique, affiche `REFUSÉE : ord-XXX.txt` pour chacune qui échoue, ou `toutes valides`. Lance-le dans l'atelier :

```bash
cd ~/crypto-akwaba
./labo sh verifier-signatures.sh donnees/ordonnances
```

Puis essaie de le tromper : copie le dossier, change une dose, supprime une signature. Une signature **absente** doit être refusée comme une fausse. C'est un oubli classique, et il a déjà permis de contourner de vrais systèmes.
