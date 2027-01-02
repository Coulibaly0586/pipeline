---
title: La porte d'entrée
points: 40
checks:
  - name: "Awa passe depuis son poste, et pas depuis un poste inconnu, ancien, prêté ou sans certificat"
    run: |-
      for p in poste-medecin aucun poste-inconnu poste-ancien poste-accueil; do ./enligne python outils/appeler.py awa GET /dossiers/D-101 --poste $p | cut -c1-3; done | sed 's/^400$/403/' | xargs
    expect:
      equals: "200 403 403 403 403"
  - name: "Sans jeton, même depuis un bon poste : 401. Et les droits de l'API s'appliquent toujours"
    run: |-
      { ./enligne python outils/appeler.py personne GET /dossiers/D-101 --poste poste-medecin; ./enligne python outils/appeler.py awa GET /dossiers/D-103 --poste poste-medecin; } | cut -c1-3 | xargs
    expect:
      equals: "401 403"
  - name: "Se déclarer « vérifié » dans un en-tête ne trompe pas le proxy"
    run: |-
      ./enligne python - <<'PY'
      import ssl, urllib.error, urllib.request
      from connexion import connecter
      j = connecter("koffi", "koffi-mot-de-passe-du-labo")["access_token"]
      e = {"Authorization": "Bearer " + j, "X-Poste-Verifie": "SUCCESS", "X-Poste-Nom": "CN=poste-accueil"}
      try: print(urllib.request.urlopen(urllib.request.Request("https://proxy:8443/dossiers/D-101/rendezvous", headers=e), context=ssl.create_default_context(cafile="tls/autorite.crt")).status)
      except urllib.error.HTTPError as r: print(r.code)
      PY
    expect:
      equals: "403"
  - name: "Le point de décision est invisible de l'extérieur, et l'API n'a aucun port ouvert"
    run: |-
      ./enligne python outils/appeler.py personne GET /decision --poste poste-medecin | cut -c1-3; docker port identites-api | wc -l | xargs
    expect:
      matches: "^404\\s+0$"
hints:
  - "« host not found in upstream » : docker compose up -d démarre aussi api et decision."
  - "docker exec identites-proxy nginx -t montre les erreurs. Après un changement : docker compose restart proxy."
  - "docker logs identites-decision montre, pour chaque requête, qui, quel poste, et la raison."
  - "Tout le monde passe ? Il manque auth_request. Personne ne passe ? Vérifie les deux en-têtes X-Poste-…"
---

Crée les certificats : l'autorité de la clinique, le proxy, et un par poste de l'inventaire.

```bash
cd ~/identites-akwaba && mkdir -p proxy
./labo python outils/postes.py
```

`poste-inconnu` est signé par une autre autorité : c'est l'ordinateur personnel d'Awa.

**À toi** : complète `proxy/entree.conf`. Avant de servir une requête, nginx en pose une autre à `/decision` : 204 laisse passer, 401 ou 403 refuse.

```nginx
# La porte d'entrée : TLS, certificat du poste, puis décision avant chaque requête
server {
    listen 8443 ssl;
    server_name proxy localhost;
    ssl_certificate     /tls/proxy.crt;
    ssl_certificate_key /tls/proxy.key;

    # le certificat du poste est demandé ; c'est la décision qui tranche s'il manque
    ssl_client_certificate /tls/autorite.crt;
    ssl_verify_client      optional;

    location / {
        # à toi : demander l'accord de /decision (auth_request)
        proxy_pass http://api:8000;
    }

    location = /decision {
        # à toi : rendre cet emplacement invisible de l'extérieur
        proxy_pass http://decision:8001;
        proxy_pass_request_body off;
        proxy_set_header Content-Length "";
        proxy_set_header X-Methode       $request_method;
        proxy_set_header X-Chemin        $request_uri;
        # à toi : transmettre le résultat de la vérification du certificat ($ssl_client_verify) dans X-Poste-Verifie
        # à toi : transmettre le nom du certificat ($ssl_client_s_dn) dans X-Poste-Nom
    }
}
```

```bash
cd ~/identites-akwaba
docker compose up -d proxy && docker compose restart proxy
for p in poste-medecin poste-ancien poste-inconnu; do ./enligne python outils/appeler.py awa GET /dossiers/D-101 --poste $p; done
docker logs identites-decision 2>&1 | tail -n 3
```

Même personne, même mot de passe, même code : seul le **poste** change la réponse. Un mot de passe et un code volés ne suffisent plus.

Dans le laboratoire, l'atelier peut encore joindre `http://api:8000` directement, parce qu'il partage le réseau. En production, seul le proxy aurait ce chemin : c'est le rôle de la **segmentation**, au cours suivant.
