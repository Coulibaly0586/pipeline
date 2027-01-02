---
title: ML-KEM, et le TLS d'aujourd'hui
points: 40
checks:
  - name: "Les deux côtés obtiennent le même secret de 32 octets"
    run: |-
      cmp postquantique/secret-akwaba postquantique/secret-lagune && wc -c < postquantique/secret-lagune | xargs
    expect:
      equals: "32"
  - name: "La capsule s'ouvre bien avec la clé privée ML-KEM-768 de Lagune"
    run: |-
      ./labo sh -c 'openssl pkeyutl -decap -inkey cles/lagune-pq.key -in postquantique/capsule -secret /tmp/s && cmp /tmp/s postquantique/secret-lagune && openssl pkey -in cles/lagune-pq.key -noout -text | head -n 1'
    expect:
      contains: "ML-KEM-768"
  - name: "postquantique/tls.txt montre que le site utilise déjà un échange hybride"
    run: |-
      grep -oE 'X25519MLKEM768' postquantique/tls.txt | head -n 1
    expect:
      equals: "X25519MLKEM768"
  - name: "postquantique/tailles.txt compare les deux clés publiques, en octets"
    run: |-
      xargs < postquantique/tailles.txt
    expect:
      equals: "x25519: 32 mlkem768: 1184"
hints:
  - "Les tailles des clés brutes sont dans la théorie. Pour les mesurer : ./labo openssl pkey -in cles/lagune-pq.pub -pubin -noout -text, et compte les octets affichés."
  - "Le site est arrêté ? docker compose up -d"
---

ML-KEM ne fonctionne pas tout à fait comme Diffie-Hellman. Akwaba prend la clé publique de Lagune et en tire **deux** choses : un secret, et une **capsule**. Elle envoie la capsule ; Lagune l'ouvre, et retrouve le secret.

```bash
cd ~/crypto-akwaba && mkdir -p postquantique
./labo openssl genpkey -algorithm ML-KEM-768 -out cles/lagune-pq.key && chmod 600 cles/lagune-pq.key
./labo openssl pkey -in cles/lagune-pq.key -pubout -out cles/lagune-pq.pub
./labo openssl pkeyutl -encap -pubin -inkey cles/lagune-pq.pub -out postquantique/capsule -secret postquantique/secret-akwaba
./labo openssl pkeyutl -decap -inkey cles/lagune-pq.key -in postquantique/capsule -secret postquantique/secret-lagune
cmp postquantique/secret-akwaba postquantique/secret-lagune && ls -l postquantique
```

Compare les deux fichiers `.pub` de Lagune :

```bash
cd ~/crypto-akwaba
cat cles/lagune.pub cles/lagune-pq.pub
```

**À toi** : note la taille des clés publiques **brutes**, en octets, dans `postquantique/tailles.txt`, en deux lignes : `x25519: N` et `mlkem768: N`.

Regarde enfin ce que ton site négocie, sans que tu aies rien demandé :

```bash
cd ~/crypto-akwaba
echo | RESEAU=crypto-akwaba_default ./labo openssl s_client -connect rdv.clinique-akwaba.example:443 \
  -servername rdv.clinique-akwaba.example -CAfile pki/racine.crt -brief 2>&1 | tee postquantique/tls.txt
```

Deux logiciels à jour suffisent : l'échange est déjà hybride. La **signature** du certificat, elle, est toujours en ECDSA : ce n'est pas l'urgence, tu sais maintenant pourquoi.
