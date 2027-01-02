---
title: Lire un message sans la clé
points: 40
checks:
  - name: "erreurs/message2.txt contient le message secret, retrouvé en entier"
    run: |-
      sha256sum < erreurs/message2.txt | cut -c1-16
    expect:
      equals: "360402539125ef1a"
  - name: "recuperer.py n'utilise que les fichiers interceptés"
    run: |-
      echo "$(grep -c 'intercepte\|message' recuperer.py | awk '{print ($1 > 0)}') $(grep -c 'cles/' recuperer.py)"
    expect:
      equals: "1 0"
hints:
  - "chiffré1 = clair1 XOR flux, et chiffré2 = clair2 XOR flux. Le flux est le même, puisque la clé et le nonce sont les mêmes."
  - "Donc clair2 = chiffré2 XOR chiffré1 XOR clair1, octet par octet : bytes(a ^ b ^ c for a, b, c in zip(c1, c2, clair1))"
  - "Lis les fichiers en binaire : Path(…).read_bytes(), et écris avec write_bytes."
---

Tu as intercepté deux messages de la direction, chiffrés en AES-256-CTR. La clé fait 256 bits : inutile d'espérer la deviner. Mais tu apprends deux choses :

- le programme utilise **toujours le même nonce** ;
- le premier message est un avis affiché dans le couloir. Tu as donc son texte clair.

```bash
cd ~/crypto-akwaba && mkdir -p erreurs
ls -l intercepte
cat intercepte/message1.txt
```

En mode CTR, AES produit un **flux** d'octets à partir de la clé et du nonce, et le message est simplement combiné à ce flux par un XOR. Même clé, même nonce : même flux.

**À toi** : écris `recuperer.py`, qui retrouve le second message et l'écrit dans `erreurs/message2.txt`. Trois lignes suffisent.

```bash
cd ~/crypto-akwaba
./labo python recuperer.py
cat erreurs/message2.txt
```

AES n'a pas cédé, la clé est toujours inconnue, et le secret est sur ton écran. Sans connaître le premier message, l'attaque est plus longue, mais reste possible : le XOR de deux textes français laisse deviner l'un et l'autre, mot après mot.
