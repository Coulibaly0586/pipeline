---
title: Créer la CA et les certificats serveur et client
points: 25
checks:
  - name: "La CA, le certificat serveur et le certificat client existent"
    run: |-
      test -f ~/docker-tls/ca.pem && test -f ~/docker-tls/server-cert.pem && test -f ~/docker-tls/cert.pem
  - name: "Le certificat serveur est bien signé par ta CA"
    run: |-
      openssl verify -CAfile ~/docker-tls/ca.pem ~/docker-tls/server-cert.pem
    expect:
      exit_code: 0
      contains: "OK"
  - name: "La clé de la CA n'est lisible que par toi (droits 400)"
    run: |-
      stat -c %a ~/docker-tls/ca-key.pem
    expect:
      equals: "400"
hints:
  - "La commande openssl genrsa -aes256 demande une phrase de passe : retiens-la, elle sert à chaque signature."
  - "Mets dans IP l'adresse réelle de ta VM : elle doit figurer dans subjectAltName, sinon le client refusera le certificat."
---

Sur le serveur, dans un dossier dédié :

```bash
mkdir -p ~/docker-tls && cd ~/docker-tls
HOST=docker-nourri          # nom de ta VM
IP=192.168.1.50             # IP de ta VM (chapitre 10 : hostname -I)

# 1. L'autorité de certification
openssl genrsa -aes256 -out ca-key.pem 4096
openssl req -new -x509 -days 365 -key ca-key.pem -sha256 -out ca.pem -subj "/CN=Nourri CA"

# 2. Le certificat SERVEUR
openssl genrsa -out server-key.pem 4096
openssl req -subj "/CN=$HOST" -sha256 -new -key server-key.pem -out server.csr
echo "subjectAltName = DNS:$HOST,IP:$IP,IP:127.0.0.1" > extfile.cnf
echo "extendedKeyUsage = serverAuth" >> extfile.cnf
openssl x509 -req -days 365 -sha256 -in server.csr -CA ca.pem -CAkey ca-key.pem \
  -CAcreateserial -out server-cert.pem -extfile extfile.cnf

# 3. Le certificat CLIENT
openssl genrsa -out key.pem 4096
openssl req -subj '/CN=client' -new -key key.pem -out client.csr
echo "extendedKeyUsage = clientAuth" > extfile-client.cnf
openssl x509 -req -days 365 -sha256 -in client.csr -CA ca.pem -CAkey ca-key.pem \
  -CAcreateserial -out cert.pem -extfile extfile-client.cnf

# 4. Nettoyage et droits
rm -f *.csr extfile*.cnf
chmod 0400 ca-key.pem key.pem server-key.pem
chmod 0444 ca.pem server-cert.pem cert.pem
sudo mkdir -p /etc/docker/certs && sudo cp ca.pem server-cert.pem server-key.pem /etc/docker/certs/
```

Note `IP:127.0.0.1` dans le certificat serveur : il permettra de tester depuis la VM elle-même.
