---
title: Le service, son nom et son certificat
points: 30
checks:
  - name: "Le service stats tourne dans back, à l'adresse 10.10.2.20, et seulement là"
    run: |-
      docker inspect -f '{{range $n, $c := .NetworkSettings.Networks}}{{$c.IPAddress}} {{end}}' "$(docker compose ps -q stats)"
    expect:
      equals: "10.10.2.20 "
  - name: "stats.memo.lab est un alias du proxy"
    run: |-
      docker compose exec -T outils dig +short stats.memo.lab | tr '\n' ' '
    expect:
      equals: "proxy.memo.lab. 10.10.1.10 "
  - name: "Le certificat de stats est signé par l'AC du lab, pour le seul nom stats.memo.lab"
    run: |-
      openssl verify -CAfile tls/ca.crt tls/stats.crt > /dev/null && openssl x509 -in tls/stats.crt -noout -ext subjectAltName | tail -n 1 | tr -d ' '
    expect:
      equals: "DNS:stats.memo.lab"
  - name: "Il est valide aujourd'hui, pour 90 jours au plus, et sa clé est en 600"
    run: |-
      a=$(openssl x509 -in tls/stats.crt -noout -checkend 0 > /dev/null && echo valide); b=$(openssl x509 -in tls/stats.crt -noout -checkend $((91 * 86400)) > /dev/null || echo court); echo "$a $b $(stat -c %a tls/stats.key)"
    expect:
      equals: "valide court 600"
hints:
  - "Le numéro de série de la zone doit augmenter, sinon CoreDNS ne voit pas le nouveau nom."
  - "Un fichier d'extensions par certificat : stats.ext, avec son propre subjectAltName."
---

Ajoute le service `stats`, son nom dans la zone `memo.lab`, et son certificat signé par l'AC du lab (voir le tableau des exigences dans la théorie).

Les vérifications regardent :

- les réseaux et l'adresse du conteneur `stats` ;
- la réponse de `dig stats.memo.lab` depuis `outils` ;
- `tls/stats.crt` (signature, noms couverts, dates) et `tls/stats.key`.
