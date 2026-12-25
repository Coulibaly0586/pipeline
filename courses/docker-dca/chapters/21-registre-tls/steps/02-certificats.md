---
title: Créer la CA et le certificat du registre
points: 20
checks:
  - name: "Le certificat du registre est signé par ta CA"
    run: |-
      openssl verify -CAfile ~/registry/certs/ca.crt ~/registry/certs/domain.crt
    expect:
      exit_code: 0
      contains: "OK"
  - name: "Le certificat est valable pour registry.nourri.local"
    run: |-
      openssl x509 -in ~/registry/certs/domain.crt -noout -ext subjectAltName
    expect:
      contains: "DNS:registry.nourri.local"
hints:
  - "Les navigateurs et Docker ne regardent plus le CN : seul le subjectAltName compte. Sans lui, le certificat est refusé."
---

```bash
mkdir -p ~/registry/certs && cd ~/registry/certs

# L'autorité de certification
openssl genrsa -out ca.key 4096
openssl req -x509 -new -key ca.key -sha256 -days 365 -out ca.crt -subj "/CN=Nourri Registry CA"

# Le certificat du registre
openssl genrsa -out domain.key 4096
openssl req -new -key domain.key -out domain.csr -subj "/CN=registry.nourri.local"
printf "subjectAltName=DNS:registry.nourri.local\nextendedKeyUsage=serverAuth\n" > ext.cnf
openssl x509 -req -in domain.csr -CA ca.crt -CAkey ca.key -CAcreateserial \
  -out domain.crt -days 365 -sha256 -extfile ext.cnf
rm domain.csr ext.cnf
```
