---
title: Le programme
points: 50
checks:
  - name: "Un colis envoyé par Akwaba est reçu à l'identique par Lagune"
    run: |-
      t=$(mktemp -d -p .); trap 'rm -rf "$t"' EXIT
      mkdir "$t/echange"; cp -r cles ./*.py "$t/"; cp donnees/patients.csv "$t/clair"
      ./labo sh -c "cd $t && python echange.py envoyer clair colis 1 && python echange.py recevoir colis recu && cmp clair recu && echo identique" | tail -n 1
    expect:
      equals: "identique"
  - name: "Le colis ne laisse rien voir, ni les patients ni le nom de l'expéditeur"
    run: |-
      t=$(mktemp -d -p .); trap 'rm -rf "$t"' EXIT
      mkdir "$t/echange"; cp -r cles ./*.py "$t/"; cp donnees/patients.csv "$t/clair"
      ./labo sh -c "cd $t && python echange.py envoyer clair colis 1" && grep -aciE 'paludisme|akwaba|lagune' "$t/colis"
    expect:
      equals: "0"
  - name: "Le même colis présenté deux fois, ou un numéro plus ancien : refusé"
    run: |-
      t=$(mktemp -d -p .); trap 'rm -rf "$t"' EXIT
      mkdir "$t/echange"; cp -r cles ./*.py "$t/"; cp donnees/perfusion.txt "$t/clair"
      ./labo sh -c "cd $t && for n in 4 5; do python echange.py envoyer clair colis\$n \$n; done; for c in colis5 colis5 colis4; do rm -f recu; python echange.py recevoir \$c recu > /dev/null 2>&1 && [ -e recu ] && echo accepté || { [ -e recu ] && echo fuite || echo refusé; }; done" | xargs
    expect:
      equals: "accepté refusé refusé"
  - name: "Un colis fabriqué par quelqu'un qui n'a pas la clé de signature d'Akwaba : refusé"
    run: |-
      t=$(mktemp -d -p .); trap 'rm -rf "$t"' EXIT
      mkdir "$t/echange"; cp -r cles ./*.py "$t/"; cp donnees/perfusion.txt "$t/clair"
      ./labo sh -c "cd $t && cp cles/akwaba-signature.key vraie && openssl genpkey -algorithm Ed25519 -out cles/akwaba-signature.key && python echange.py envoyer clair colis 1 && cp vraie cles/akwaba-signature.key; python echange.py recevoir colis recu > /dev/null 2>&1 && echo accepté || { [ -e recu ] && echo fuite || echo refusé; }" | tail -n 1
    expect:
      equals: "refusé"
  - name: "Un octet changé n'importe où dans le colis : refusé"
    run: |-
      t=$(mktemp -d -p .); trap 'rm -rf "$t"' EXIT
      mkdir "$t/echange"; cp -r cles ./*.py "$t/"; cp donnees/perfusion.txt "$t/clair"
      ./labo sh -c "cd $t && python echange.py envoyer clair colis 1 && python -c \"
      import subprocess, sys
      d = open('colis', 'rb').read(); n = 0
      for i in (0, 40, len(d) // 2, len(d) - 1):
          f = bytearray(d); f[i] ^= 1; open('faux', 'wb').write(f)
          n += subprocess.run([sys.executable, 'echange.py', 'recevoir', 'faux', 'recu'], capture_output=True).returncode != 0
      print(n, 'refus sur 4')\"" | tail -n 1
    expect:
      equals: "4 refus sur 4"
  - name: "Le destinataire fait partie de ce qui est signé : un colis signé pour un autre est refusé"
    run: |-
      t=$(mktemp -d -p .); trap 'rm -rf "$t"' EXIT
      mkdir "$t/echange"; cp -r cles ./*.py "$t/"; cp donnees/perfusion.txt "$t/clair"
      for e in key pub; do cp "cles/lagune.$e" "$t/cles/autres.$e"; done; sed -E "s/([\"'])lagune[\"']/\1autres\1/g" echange.py > "$t/detourne.py"
      cmp -s echange.py "$t/detourne.py" && echo "destinataire absent" || ./labo sh -c "cd $t && python detourne.py envoyer clair colis 1 && { python echange.py recevoir colis recu > /dev/null 2>&1 && echo accepté || echo refusé; }" | tail -n 1
    expect:
      equals: "refusé"
hints:
  - "Réutilise le chapitre 4 : from envelopper import fermer, ouvrir. Ces deux fonctions prennent et rendent des octets."
  - "Construis un en-tête JSON (de, pour, numero), sa longueur sur 4 octets, puis le contenu. Signe l'ensemble, et mets les 64 octets de signature devant."
  - "Ed25519 : serialization.load_pem_private_key(pem, None).sign(message) ; côté public, verify(signature, message) lève InvalidSignature."
  - "Retiens les numéros reçus dans echange/recus.txt, et n'accepte que plus grand que le dernier. N'écris le fichier reçu qu'une fois TOUS les contrôles passés."
---

Akwaba a besoin d'une clé de signature. Lagune a déjà sa paire de chiffrement :

```bash
cd ~/crypto-akwaba
./labo openssl genpkey -algorithm Ed25519 -out cles/akwaba-signature.key && chmod 600 cles/akwaba-signature.key
./labo openssl pkey -in cles/akwaba-signature.key -pubout -out cles/akwaba-signature.pub
```

**À toi** : écris `echange.py`, avec ces deux commandes :

```text
./labo python echange.py envoyer  CLAIR COLIS NUMERO
./labo python echange.py recevoir COLIS CLAIR
```

Le contrat :

- `envoyer` signe avec `cles/akwaba-signature.key`, et chiffre pour `cles/lagune.pub` ;
- `recevoir` ouvre avec `cles/lagune.key`, vérifie avec `cles/akwaba-signature.pub`, et garde les numéros acceptés dans `echange/recus.txt` ;
- l'en-tête signé contient l'expéditeur, le **destinataire** (la valeur `"lagune"`) et le **numéro** de l'envoi ;
- en cas de refus : un message commençant par `REFUSÉ`, un code de sortie différent de 0, et **aucun fichier écrit**.

Les vérifications travaillent dans une copie : ton journal `echange/recus.txt` n'est pas touché.
