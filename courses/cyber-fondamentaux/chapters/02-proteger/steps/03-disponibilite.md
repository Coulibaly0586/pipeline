---
title: Perdre l'agenda, et le retrouver
points: 30
checks:
  - name: "La panne a été observée : disponibilite/panne.txt contient la réponse 503"
    run: |-
      grep -c '503' disponibilite/panne.txt
    expect:
      gt: 0
  - name: "Une archive de sauvegardes/ contient l'agenda, lisible et complet"
    run: |-
      python3 - <<'PY'
      import glob, json, tarfile
      bons = 0
      for f in glob.glob("sauvegardes/agenda-*.tar.gz"):
          with tarfile.open(f) as a:
              bons += any(m.name.endswith("rendezvous.json") and len(json.load(a.extractfile(m))) == 36 for m in a)
      print("sauvegarde complète" if bons else "aucune sauvegarde valable de l'agenda")
      PY
    expect:
      equals: "sauvegarde complète"
  - name: "L'agenda est revenu : 36 rendez-vous"
    run: |-
      curl -s http://127.0.0.1:8040/rendezvous | python3 -c "import json, sys; print(json.load(sys.stdin)['rendezvous'])"
    expect:
      equals: "36"
  - name: "Le temps de remise en service est noté dans disponibilite/rto.txt, en secondes"
    run: |-
      head -n 1 disponibilite/rto.txt
    expect:
      matches: "^[0-9]+$"
hints:
  - "L'agenda effacé avant d'être sauvegardé ? Récupère donnees/rendezvous.json depuis le dépôt du cours, comme à la première étape."
  - "L'archive doit s'appeler agenda-quelquechose.tar.gz, dans le dossier sauvegardes."
---

Une sauvegarde qu'on n'a jamais restaurée est un espoir, pas une sauvegarde. Fais-en une, et **vérifie-la** avant de t'y fier :

```bash
cd ~/cyber-akwaba && mkdir -p disponibilite
tar -czf "sauvegardes/agenda-$(date +%F).tar.gz" donnees/rendezvous.json
tar -tzvf sauvegardes/agenda-*.tar.gz
```

Provoque la panne, et garde-en la preuve :

```bash
cd ~/cyber-akwaba
date +%s > disponibilite/debut
rm donnees/rendezvous.json
curl -s -i http://127.0.0.1:8040/rendezvous | tee disponibilite/panne.txt
```

`503` : le service est indisponible. À l'accueil, la file s'allonge.

Restaure, et mesure le temps écoulé :

```bash
cd ~/cyber-akwaba
tar -xzf "$(ls -t sauvegardes/agenda-*.tar.gz | head -n 1)"
curl -s http://127.0.0.1:8040/rendezvous
echo $(( $(date +%s) - $(cat disponibilite/debut) )) | tee disponibilite/rto.txt
```

Quelques secondes, avec un seul fichier et la commande sous les yeux. Le vrai RTO d'une entreprise se mesure pareil, en conditions réelles : il compte aussi le temps de s'apercevoir de la panne, de trouver la bonne personne et de transférer des téraoctets.

> Cette sauvegarde est **sur la même machine** que l'original. Contre une fausse manœuvre, elle suffit. Contre un rançongiciel ou un incendie, elle disparaît avec le reste : relis la règle 3-2-1.
