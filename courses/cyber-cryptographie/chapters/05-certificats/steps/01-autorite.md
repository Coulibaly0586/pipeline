---
title: L'autorité de la clinique
points: 40
checks:
  - name: "Le certificat du serveur est valable pour rdv.clinique-akwaba.example, et signé par la racine"
    run: |-
      ./labo openssl verify -CAfile pki/racine.crt -purpose sslserver -verify_hostname rdv.clinique-akwaba.example tls/serveur/serveur.crt
    expect:
      equals: "tls/serveur/serveur.crt: OK"
  - name: "Il ne l'est pas pour un autre nom"
    run: |-
      ./labo openssl verify -CAfile pki/racine.crt -verify_hostname autre.example tls/serveur/serveur.crt 2>&1 | grep -c "hostname mismatch"
    expect:
      equals: "1"
  - name: "Il ne peut pas signer d'autres certificats, et dure 100 jours au plus"
    run: |-
      ./labo python -c "
      from cryptography import x509
      c = x509.load_pem_x509_certificate(open('tls/serveur/serveur.crt', 'rb').read())
      print(c.extensions.get_extension_for_class(x509.BasicConstraints).value.ca, (c.not_valid_after_utc - c.not_valid_before_utc).days <= 100)"
    expect:
      equals: "False True"
  - name: "La clé de la racine n'est pas dans le dossier donné au serveur web"
    run: |-
      echo "$(ls tls/serveur | xargs) | $(cmp -s pki/racine.key tls/serveur/serveur.key && echo identiques || echo distinctes)"
    expect:
      equals: "serveur.crt serveur.key | distinctes"
hints:
  - "« hostname mismatch » sur le bon nom : il manque dans subjectAltName. Le champ CN seul ne compte plus."
  - "Quatre lignes dans pki/serveur.ext : basicConstraints, keyUsage, extendedKeyUsage, subjectAltName. Ajoute critical, devant CA:FALSE et digitalSignature."
---

D'abord la racine : une paire de clés, et un certificat qui se signe lui-même. Elle a le droit de signer des certificats, et rien d'autre.

```bash
cd ~/crypto-akwaba && mkdir -p pki tls/serveur
./labo openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -noenc \
  -keyout pki/racine.key -out pki/racine.crt -days 3650 -subj "/O=Clinique Akwaba/CN=Akwaba Racine" \
  -addext "basicConstraints=critical,CA:TRUE,pathlen:0" -addext "keyUsage=critical,keyCertSign,cRLSign"
chmod 600 pki/racine.key
./labo openssl x509 -in pki/racine.crt -noout -subject -issuer -dates
```

Ensuite le serveur. Il garde sa clé privée, et envoie une **demande de signature** (CSR) qui ne contient que la publique :

```bash
cd ~/crypto-akwaba
./labo openssl req -new -newkey ec -pkeyopt ec_paramgen_curve:P-256 -noenc \
  -keyout tls/serveur/serveur.key -out pki/serveur.csr -subj "/CN=rdv.clinique-akwaba.example"
```

**À toi** : c'est l'**autorité** qui décide de ce que le certificat permet, pas le demandeur. Écris `pki/serveur.ext`, avec une ligne par extension :

- `basicConstraints` : ce n'est **pas** une autorité ;
- `keyUsage` : `digitalSignature` ;
- `extendedKeyUsage` : `serverAuth` ;
- `subjectAltName` : le nom `rdv.clinique-akwaba.example`, au format `DNS:nom`.

Puis signe, pour 90 jours :

```bash
cd ~/crypto-akwaba
./labo openssl x509 -req -in pki/serveur.csr -CA pki/racine.crt -CAkey pki/racine.key \
  -days 90 -sha256 -extfile pki/serveur.ext -out tls/serveur/serveur.crt
./labo openssl verify -CAfile pki/racine.crt -verify_hostname rdv.clinique-akwaba.example tls/serveur/serveur.crt
```

> Qui possède `racine.key` peut se faire passer pour **n'importe quel site** auprès de ceux qui font confiance à cette racine. N'installe pas celle-ci dans ton système : le labo la donne à chaque commande avec `-CAfile`.
