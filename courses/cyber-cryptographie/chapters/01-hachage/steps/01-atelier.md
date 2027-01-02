---
title: L'atelier, et l'effet avalanche
points: 30
checks:
  - name: "L'atelier fournit OpenSSL 3.5 et les bibliothèques du cours"
    run: |-
      ./labo python -c "import argon2, cryptography, ssl; print(ssl.OPENSSL_VERSION_INFO[:2] >= (3, 5), cryptography.__version__)"
    expect:
      equals: "True 51.0.1"
  - name: "Il travaille sans réseau : tes clés ne peuvent pas en sortir"
    run: |-
      ./labo python -c "import socket; socket.create_connection(('1.1.1.1', 443), 3)" 2> /dev/null && echo "réseau ouvert" || echo "isolé"
    expect:
      equals: "isolé"
  - name: "hachage/avalanche.txt contient deux empreintes SHA-256 différentes : l'ordonnance, et la même avec une dose changée"
    run: |-
      a=$(sha256sum < donnees/ordonnances/ord-001.txt | cut -c1-64); grep -oE '[0-9a-f]{64}' hachage/avalanche.txt | sort -u | wc -l | xargs; grep -c "$a" hachage/avalanche.txt
    expect:
      matches: "^2\\s+[1-9]"
hints:
  - "./labo: Permission denied : chmod +x labo."
  - "« Unable to find image crypto-akwaba » : construis-la avec docker build -t crypto-akwaba ."
---

Il te faut un terminal Linux (ou WSL), Docker, et les bases du cours **Fondamentaux de la cybersécurité**. Les scripts sont en Python : il suffit de savoir en lire un petit.

```bash
mkdir -p ~/crypto-akwaba && cd ~/crypto-akwaba
git clone --depth 1 --filter=blob:none --sparse https://github.com/Coulibaly0586/pipeline.git /tmp/pipeline
git -C /tmp/pipeline sparse-checkout set projets/crypto-akwaba
cp -r /tmp/pipeline/projets/crypto-akwaba/. . && rm -rf /tmp/pipeline
cat README.md labo
```

`./labo` lance une commande dans une image où tout est à la bonne version, **sans accès au réseau** :

```bash
cd ~/crypto-akwaba
docker build -t crypto-akwaba .
./labo openssl version
./labo python -c "import cryptography; print('cryptography', cryptography.__version__)"
```

Change **un chiffre** dans une ordonnance, et compare les empreintes :

```bash
cd ~/crypto-akwaba && mkdir -p hachage
sha256sum < donnees/ordonnances/ord-001.txt | tee hachage/avalanche.txt
sed '1s/001/002/' donnees/ordonnances/ord-001.txt | sha256sum | tee -a hachage/avalanche.txt
```

Rien en commun. C'est l'**effet avalanche** : une empreinte ne dit pas « presque pareil », seulement « identique » ou « différent ».
