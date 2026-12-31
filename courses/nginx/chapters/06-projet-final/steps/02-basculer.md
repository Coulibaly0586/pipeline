---
title: Basculer, mesurer, revenir
points: 60
checks:
  - name: "basculer.sh vert : Mémo sert la 2.1.0"
    run: |-
      ./basculer.sh vert > /dev/null 2>&1; curl -s http://127.0.0.1:8090/api/sante | python3 -c "import json, sys; print(json.load(sys.stdin)['version'])"
    expect:
      equals: "2.1.0"
  - name: "basculer.sh bleu : retour arrière en une commande (2.0.0), puis de nouveau vert"
    run: |-
      ./basculer.sh bleu > /dev/null 2>&1; a=$(curl -s http://127.0.0.1:8090/api/sante | python3 -c "import json, sys; print(json.load(sys.stdin)['version'])"); ./basculer.sh vert > /dev/null 2>&1; b=$(curl -s http://127.0.0.1:8090/api/sante | python3 -c "import json, sys; print(json.load(sys.stdin)['version'])"); echo "$a $b"
    expect:
      equals: "2.0.0 2.1.0"
  - name: "Il refuse de basculer vers un groupe en panne (code non nul, rien ne change)"
    run: |-
      ./basculer.sh bleu > /dev/null 2>&1; docker compose stop memo-vert1 memo-vert2 memo-vert3 > /dev/null 2>&1; ./basculer.sh vert > /dev/null 2>&1; code=$?; v=$(curl -s http://127.0.0.1:8090/api/sante | python3 -c "import json, sys; print(json.load(sys.stdin)['version'])"); docker compose start memo-vert1 memo-vert2 memo-vert3 > /dev/null 2>&1; sleep 4; ./basculer.sh vert > /dev/null 2>&1; echo "code=$code version=$v"
    expect:
      matches: '^code=[1-9][0-9]* version=2\.0\.0$'
  - name: "La mesure pendant la bascule : au moins 200 requêtes, toutes réussies"
    run: |-
      python3 -c "c = [l.strip() for l in open('mesure-bascule.txt') if l.strip()]; e = [x for x in c if x != '200']; print('zéro erreur' if len(c) >= 200 and not e else f'{len(c)} requêtes, {len(e)} erreurs')"
    expect:
      equals: "zéro erreur"
hints:
  - "La vérification du groupe cible, depuis le proxy : docker compose exec -T proxy wget -qO- http://memo-vert1:8080/sante"
  - "Si nginx -t échoue après l'écriture d'actif.inc, remets l'ancien fichier avant de quitter (cp actif.inc.avant actif.inc)."
  - "La version attendue après la bascule : 2.0.0 pour bleu, 2.1.0 pour vert."
---

Écris `~/memo-nginx/basculer.sh <bleu|vert>`, le script de bascule de la théorie (vérifier, écrire, tester, recharger, vérifier), puis bascule vers le **vert** pendant qu'un client mesure :

```bash
cd ~/memo-nginx
chmod +x basculer.sh
for i in $(seq 300); do
  curl -s -o /dev/null -m 2 -w '%{http_code}\n' http://127.0.0.1:8090/api/sante
  sleep 0.05
done > mesure-bascule.txt &
sleep 3
./basculer.sh vert
wait
sort mesure-bascule.txt | uniq -c
```

Puis entraîne-toi au retour arrière : `./basculer.sh bleu`, vérifie la version, et `./basculer.sh vert`.

✔️ **Fin du cours.** Une fois les six chapitres validés, le certificat « Nginx - servir, répartir, protéger » s'ajoute à ton profil.
