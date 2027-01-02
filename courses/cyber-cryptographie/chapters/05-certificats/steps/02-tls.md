---
title: Le site en HTTPS, et ses pannes
points: 40
checks:
  - name: "La connexion au site est vérifiée, en TLS 1.3"
    run: |-
      echo | RESEAU=crypto-akwaba_default ./labo openssl s_client -connect rdv.clinique-akwaba.example:443 -servername rdv.clinique-akwaba.example -CAfile pki/racine.crt -verify_hostname rdv.clinique-akwaba.example -brief 2>&1 | grep -E '^(Protocol version|Verification)' | xargs
    expect:
      equals: "Protocol version: TLSv1.3 Verification: OK"
  - name: "TLS 1.1 est refusé"
    run: |-
      echo | RESEAU=crypto-akwaba_default ./labo openssl s_client -connect rdv.clinique-akwaba.example:443 -tls1_1 -cipher 'ALL:@SECLEVEL=0' -brief 2>&1 | grep -c 'alert protocol version'
    expect:
      equals: "1"
  - name: "tls/diagnostics.csv relie chaque numéro d'erreur à sa cause"
    run: |-
      python3 - <<'PY'
      import csv
      bon = {"20": "autorite_inconnue", "62": "nom_different", "10": "expire"}
      r = {x["erreur"]: x["cause"] for x in csv.DictReader(open("tls/diagnostics.csv", encoding="utf-8"))}
      print("juste" if r == bon else "à revoir : " + ", ".join(sorted(k for k in bon if r.get(k) != bon[k])))
      PY
    expect:
      equals: "juste"
hints:
  - "Le conteneur s'arrête aussitôt : docker logs crypto-site. Il lui faut tls/serveur/serveur.crt et serveur.key."
  - "La date d'un contrôle se choisit : openssl verify -attime $(date -d '+200 days' +%s) …"
---

```bash
cd ~/crypto-akwaba
cat tls/nginx.conf
docker compose up -d
```

L'atelier n'a pas de réseau par défaut. La variable `RESEAU` le raccorde à celui du site, et à lui seul :

```bash
cd ~/crypto-akwaba
echo | RESEAU=crypto-akwaba_default ./labo openssl s_client -connect rdv.clinique-akwaba.example:443 \
  -servername rdv.clinique-akwaba.example -CAfile pki/racine.crt -verify_hostname rdv.clinique-akwaba.example -brief
```

Lis la réponse ligne par ligne : la version, l'algorithme de chiffrement, le certificat, la vérification, le nom, et le groupe utilisé pour l'échange de clés. Garde cette dernière ligne en tête jusqu'au chapitre 7.

Maintenant, les trois pannes que tu rencontreras toute ta carrière. Provoque-les :

```bash
cd ~/crypto-akwaba
./labo openssl verify tls/serveur/serveur.crt || true
./labo openssl verify -CAfile pki/racine.crt -verify_hostname www.clinique-akwaba.example tls/serveur/serveur.crt || true
./labo openssl verify -CAfile pki/racine.crt -attime "$(date -d '+200 days' +%s)" tls/serveur/serveur.crt || true
```

**À toi** : relève le numéro après `error`, et remplis `tls/diagnostics.csv`. Les causes possibles : `autorite_inconnue`, `nom_different`, `expire`.

```text
erreur,cause
…,…
```

Aucune de ces trois pannes ne se règle en désactivant la vérification. On installe la bonne racine, on demande un certificat avec le bon nom, ou on automatise le renouvellement.
