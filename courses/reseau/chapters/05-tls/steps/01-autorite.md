---
title: Une autorité de certification
points: 40
checks:
  - name: "Le certificat de Mémo est signé par ton AC"
    run: |-
      openssl verify -CAfile tls/ca.crt tls/memo.crt
    expect:
      equals: "tls/memo.crt: OK"
  - name: "Il couvre www.memo.lab et api.memo.lab (SAN)"
    run: |-
      openssl x509 -in tls/memo.crt -noout -ext subjectAltName | tail -n 1 | tr -d ' '
    expect:
      equals: "DNS:www.memo.lab,DNS:api.memo.lab"
  - name: "Il est valide aujourd'hui, pour 90 jours au plus"
    run: |-
      a=$(openssl x509 -in tls/memo.crt -noout -checkend 0 > /dev/null && echo valide); b=$(openssl x509 -in tls/memo.crt -noout -checkend $((91 * 86400)) > /dev/null || echo court); echo "$a $b"
    expect:
      equals: "valide court"
  - name: "Les clés privées ne sont lisibles que par toi (600)"
    run: |-
      stat -c %a tls/ca.key tls/memo.key | tr '\n' ' '
    expect:
      equals: "600 600 "
hints:
  - "Le SAN vient du fichier memo.ext, passé à la signature avec -extfile."
  - "openssl x509 -in tls/memo.crt -noout -text : tout le contenu du certificat."
---

L'autorité de certification du lab, puis un certificat pour Mémo, signé par elle :

```bash
cd ~/memo-reseau && mkdir -p tls && cd tls
umask 077
# L'AC : une clé et un certificat autosigné, valable un an
openssl req -x509 -newkey rsa:3072 -nodes -keyout ca.key -out ca.crt -days 365 -subj "/CN=AC du lab Memo"
# La clé du serveur, et sa demande de signature (CSR)
openssl req -newkey rsa:2048 -nodes -keyout memo.key -out memo.csr -subj "/CN=www.memo.lab"
umask 022
```

Les extensions du certificat, `tls/memo.ext` : les noms couverts (SAN), et l'usage (serveur TLS).

```text
subjectAltName = DNS:www.memo.lab, DNS:api.memo.lab
extendedKeyUsage = serverAuth
```

La signature par l'AC, pour 90 jours :

```bash
cd ~/memo-reseau/tls
openssl x509 -req -in memo.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out memo.crt -days 90 -extfile memo.ext
cd ..
openssl verify -CAfile tls/ca.crt tls/memo.crt
openssl x509 -in tls/memo.crt -noout -subject -issuer -dates -ext subjectAltName
ls -l tls/
```

`ca.key` est la clé la plus précieuse du lab : elle signe tout. En entreprise, elle vit hors ligne, ou dans un HSM, ou dans Vault (moteur **PKI**).
